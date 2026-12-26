### The figures of the passages that an assistant finds (#652)

An assistant with Knowledge Bases reads a description of each figure in the passages it finds. It can now receive the picture too, for questions that depend on a diagram, a chart or a map.

It is off by default, also in a new organization. An organization administrator allows it in **Settings > Knowledge Base > Figures for the assistants**. A teacher then turns on **Include images from retrieved passages** in the assistant, below its Knowledge Bases. The assistant needs vision and a model that reads images. `lamb-cli` and LEGATUS use `--retrieved-images` and `--no-retrieved-images`.

LAMB sends only the figures of the passages found, each one once and up to six for each answer, with their source and description. They go to the provider that already receives the text, and they add to the cost of the answer. If the model refuses them, or if the permission is withdrawn, the assistant answers with the passages and the descriptions. A figure that a teacher left out of the document is not sent.

It works with the OpenAI connector. The Ollama connector sends only text for now. Students do not see the picture in the chat yet. The form of the assistant may take up to an hour to offer the option after the administrator allows it.
