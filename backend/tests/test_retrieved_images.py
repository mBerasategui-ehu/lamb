"""Who decides that an assistant receives the figures of its passages, and what happens when it cannot (#652)."""
import json
from types import SimpleNamespace

import httpx
import openai as sdk
import pytest

from lamb.completions import main as runner
from lamb.completions.connectors import openai
from lamb.knowledge import figures
from tests.test_admin_keys import place  # noqa: F401
from tests.test_scenario_completion_pipeline import MESSAGES, case  # noqa: F401

PASSAGE = "[Source: Guide, p. 3]\n[Figure: The sand filter]"


@pytest.fixture
def tutor(case, monkeypatch):  # noqa: F811
    async def passages(*args, **kwargs):
        return {"context": PASSAGE, "sources": [],
                "figures": [{"where": (), "name": "one.png", "source": "Guide, p. 3", "description": "The sand filter"}]}

    monkeypatch.setattr(runner, "get_rag_context", passages)
    monkeypatch.setattr(figures, "_read", lambda figure: ("image/png", b"picture"))
    org = case.teacher["organization_id"]

    def setting(allowed=True, vision=True, retrieved=True, connector="openai"):
        config = case.db.get_organization_by_id(org)["config"]
        config["setups"]["default"]["library"] = {"retrieved_images": allowed}
        case.db.update_organization_config(org, config)
        assistant = case.db.get_assistant_by_id(case.aid)
        assistant.prompt_template = "Context {context} Question {user_input}"
        assistant.api_callback = json.dumps({**json.loads(assistant.api_callback), "connector": connector,
                                             "capabilities": {"vision": vision, "retrieved_images": retrieved}})
        assert case.db.update_assistant(case.aid, assistant)

    def ask(**options):
        return case.client.post(f"/creator/assistant/{case.aid}/chat/completions", headers=case.headers,
                                json={"messages": MESSAGES, "stream": False, "persist_chat": False, **options})

    return SimpleNamespace(setting=setting, ask=ask, sent=case.sent, monkeypatch=monkeypatch)


def pictures(request):
    return str(request["messages"]).count("data:image/png;base64,")


def test_the_organization_and_the_teacher_both_decide(tutor):
    tutor.setting()
    assert tutor.ask().is_success
    content = tutor.sent[-1]["messages"][-1]["content"]
    assert [part["type"] for part in content] == ["text", "text", "text", "image_url"]
    assert PASSAGE in content[0]["text"] and content[2]["text"] == PASSAGE.replace("\n", " ")
    assert not any("figure" in part for part in content), "Only what the provider knows"
    for off in ({"allowed": False}, {"vision": False}, {"retrieved": False}, {"allowed": "yes"}):
        tutor.setting(**off)
        assert tutor.ask().is_success
        assert pictures(tutor.sent[-1]) == 0 and PASSAGE in tutor.sent[-1]["messages"][-1]["content"]


def test_a_preview_names_the_figures_without_their_data(tutor):
    tutor.setting()
    seen = tutor.ask(debug_bypass=True).json()
    assert "[Figure: The sand filter] (picture)" in seen["prepared_messages"][-1]["content"]
    assert "base64" not in json.dumps(seen) and not tutor.sent


def refusal(status, **body):
    response = httpx.Response(status, request=httpx.Request("POST", "http://model.invalid"))
    return sdk.APIStatusError("private detail", response=response, body=body)


def test_a_model_that_is_gone_is_not_a_refusal():
    assert openai._refused(refusal(404, message="No endpoints found that support image input"))
    assert not openai._refused(refusal(404, code="model_not_found"))
    assert not openai._refused(refusal(429)) and not openai._refused(refusal(401))


@pytest.mark.parametrize("stream", [True, False])
def test_a_model_that_refuses_them_answers_without_them(tutor, stream):
    tutor.setting()
    asked = []

    class Chunk:
        usage = None

        def model_dump_json(self):
            return json.dumps({"choices": [{"index": 0, "delta": {"content": "The gravel"}, "finish_reason": "stop"}]})

    async def chunks():
        yield Chunk()

    async def create(**params):
        asked.append(pictures(params))
        if asked[-1]:
            raise refusal(400, message="content must be a string")
        assert PASSAGE in params["messages"][-1]["content"]
        return chunks() if stream else SimpleNamespace(model_dump=lambda: {
            "usage": {}, "choices": [{"index": 0, "message": {"role": "assistant", "content": "The gravel"}, "finish_reason": "stop"}]})

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    tutor.monkeypatch.setattr(openai, "_get_openai_client", lambda *args, **kwargs: client)
    answer = tutor.ask(stream=stream)
    assert answer.is_success and "The gravel" in answer.text and "error" not in answer.text
    assert asked == [1, 0]
