import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/svelte';
import { addMessages, init } from 'svelte-i18n';
import en from '$lib/locales/en.json';
import { apiJson as request } from '$lib/services/apiClient';
import OrgLibraryPermission from './OrgLibraryPermission.svelte';

vi.mock('$lib/services/apiClient', () => ({ apiJson: vi.fn() }));
const apiJson = vi.mocked(request);
addMessages('en', en);
init({ initialLocale: 'en', fallbackLocale: 'en' });
afterEach(() => { cleanup(); vi.resetAllMocks(); });
const text = en.documentSummaries;
const summaries = { name: 'document-summaries', text: 'documentSummaries' };
const service = { provider: 'openai', model: 'fast', ready: true };

it('is off until an administrator allows it, and says who receives the text', async () => {
	apiJson.mockResolvedValueOnce({ enabled: false, service });
	render(OrgLibraryPermission, { ...summaries, orgSlug: 'biology' });
	const box = await screen.findByLabelText(text.allow);
	expect(box).not.toBeChecked();
	expect(screen.getByText(/fast \(openai\)/)).toBeInTheDocument();
	apiJson.mockResolvedValueOnce({ enabled: true, service });
	await fireEvent.click(box);
	expect(apiJson).toHaveBeenLastCalledWith('/admin/org-admin/settings/document-summaries?org=biology',
		{ method: 'PUT', body: JSON.stringify({ enabled: true }) });
	expect(box).toBeChecked();
	apiJson.mockRejectedValueOnce(new Error('private detail'));
	await fireEvent.click(box);
	expect(await screen.findByRole('alert')).toHaveTextContent(text.failed);
	expect(box).toBeChecked();
});

it('warns when there is no fast model', async () => {
	apiJson.mockResolvedValueOnce({ enabled: true, service: { provider: '', model: '', ready: false } });
	render(OrgLibraryPermission, summaries);
	expect(await screen.findByText(text.none)).toBeInTheDocument();
});

it('allows the figures of the passages, with its own address and texts', async () => {
	apiJson.mockResolvedValueOnce({ enabled: false });
	render(OrgLibraryPermission, { name: 'retrieved-images', text: 'retrievedImages', orgSlug: 'biology' });
	apiJson.mockResolvedValueOnce({ enabled: true });
	await fireEvent.click(await screen.findByLabelText(en.retrievedImages.allow));
	expect(apiJson).toHaveBeenLastCalledWith('/admin/org-admin/settings/retrieved-images?org=biology',
		{ method: 'PUT', body: JSON.stringify({ enabled: true }) });
	expect(screen.queryByText(text.none)).not.toBeInTheDocument();
});
