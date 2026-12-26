import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/svelte';
import { addMessages, init } from 'svelte-i18n';
import en from '$lib/locales/en.json';
import ConfigurationPanel from './ConfigurationPanel.svelte';

const capabilities = vi.hoisted(() => ({ retrieved_images: true }));
vi.mock('$lib/stores/assistantConfigStore', async () => {
	const { readable } = await import('svelte/store');
	return { assistantConfigStore: readable({ systemCapabilities: capabilities }) };
});
addMessages('en', en);
init({ initialLocale: 'en', fallbackLocale: 'en' });
afterEach(() => { cleanup(); capabilities.retrieved_images = true; });

const text = en.assistants.form.retrievedImages;
const show = (props = {}) => render(ConfigurationPanel, { formState: 'edit', selectedConnector: 'openai', selectedLlm: 'eyes',
	ragProcessors: ['no_rag', 'context_aware_rag'], selectedRagProcessor: 'context_aware_rag', visionEnabled: true, onchange: () => {}, ...props });

it('offers the figures where a model that sees searches the Knowledge Bases', async () => {
	const onchange = vi.fn();
	show({ onchange });
	const box = screen.getByLabelText(new RegExp(text.label));
	expect(box).not.toBeChecked();
	await fireEvent.click(box);
	expect(box).toBeChecked();
	expect(onchange).toHaveBeenCalled();
	await fireEvent.click(screen.getByLabelText(new RegExp(en.assistants.form.vision.label)));
	expect(screen.queryByText(text.label)).not.toBeInTheDocument();
});

it('is not offered without Knowledge Bases or without permission', () => {
	show({ selectedRagProcessor: 'no_rag' });
	expect(screen.queryByText(text.label)).not.toBeInTheDocument();
	cleanup();
	capabilities.retrieved_images = false;
	show();
	expect(screen.queryByText(text.label)).not.toBeInTheDocument();
});

it('says that a saved choice has no effect when the organization withdraws it', () => {
	capabilities.retrieved_images = false;
	show({ retrievedImages: true });
	expect(screen.getByText(text.notAllowed)).toBeInTheDocument();
	expect(screen.getByLabelText(new RegExp(text.label))).toBeChecked();
});
