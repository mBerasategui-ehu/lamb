<!-- One thing that a model may do with the Library documents of the organization. Off until an administrator allows it. -->
<script>
    import { _ } from '$lib/i18n';
    import { apiJson } from '$lib/services/apiClient';

    /** @typedef {{ enabled: boolean, service?: { provider: string, model: string, ready: boolean } }} Setting */
    /** `name` ends the address of the setting and `text` is the section of its texts. */
    let { name = '', text = '', orgSlug = /** @type {string | null} */ (null) } = $props();
    let setting = $state(/** @type {Setting | null} */ (null));
    let saving = $state(false);
    let failed = $state(false);
    const path = $derived(`/admin/org-admin/settings/${name}${orgSlug ? `?org=${encodeURIComponent(orgSlug)}` : ''}`);

    $effect(() => {
        const wanted = path;
        setting = null;
        failed = false;
        apiJson(wanted).then((found) => { if (wanted === path) setting = found; })
            .catch(() => { if (wanted === path) failed = true; });
    });

    /** @param {Event & { currentTarget: HTMLInputElement }} event */
    async function change(event) {
        const wanted = path;
        const box = event.currentTarget;
        saving = true;
        failed = false;
        try {
            const found = await apiJson(wanted, { method: 'PUT', body: JSON.stringify({ enabled: box.checked }) });
            if (wanted === path) setting = found;
        } catch {
            if (wanted !== path) return;
            failed = true;
            box.checked = !!setting?.enabled;
        } finally {
            saving = false;
        }
    }
</script>

<section aria-label={$_(`${text}.title`)} class="mb-6 rounded-lg bg-white p-6 shadow">
    <h3 class="text-lg font-medium text-gray-900">{$_(`${text}.title`)}</h3>
    <p class="mt-1 text-sm text-gray-600">{$_(`${text}.help`)}</p>
    {#if failed}<p role="alert" class="mt-3 text-sm text-red-700">{$_(`${text}.failed`)}</p>{/if}
    {#if setting}
        <label class="mt-4 flex items-center gap-2 text-sm font-medium text-gray-700">
            <input type="checkbox" checked={setting.enabled} disabled={saving} onchange={change} />
            {$_(`${text}.allow`)}
        </label>
        {#if setting.service}
            <p class="mt-2 text-sm {setting.service.ready ? 'text-gray-600' : 'text-amber-800'}">
                {setting.service.ready
                    ? $_(`${text}.service`, { values: { provider: setting.service.provider, model: setting.service.model } })
                    : $_(`${text}.none`)}
            </p>
        {/if}
    {/if}
</section>
