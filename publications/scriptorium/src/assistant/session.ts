/** Asking Claude: sending a question with its context, receiving the reply, acting on proposals. */
import { parseReply } from '../domain/proposals';
import type { ChatMessage, Proposal, ProposalState, Quote } from '../domain/types';
import { newId } from '../domain/types';
import { addAnchor, anchorRange, clearAnchors, removeAnchors } from '../editor/anchors';
import { applyProposal, showPassage } from '../editor/apply';
import { toMarkdown } from '../editor/markdown';
import { capability, type SampleError } from '../platform/claude';
import { activeRecord, activeReference, saveThread } from '../shell/desk';
import { showPane } from '../shell/panes';
import { app } from '../shell/store';
import { buildTurns, failureCopy } from './prompt';

let controller: AbortController | null = null;

/** Codes that mean Claude will not work for the rest of this visit. */
const PERMANENT = new Set(['not_granted', 'sampling_disabled', 'not_declared', 'capability_disabled', 'capability_removed']);

function patchMessage(id: string, change: Partial<ChatMessage>): void {
  app().set({ thread: app().thread.map((message) => (message.id === id ? { ...message, ...change } : message)) });
}

/** Open the Claude pane and put the cursor in its box. */
export function openAssistant(): void {
  showPane('assistant');
  app().set({ composerFocus: app().composerFocus + 1, focusMode: false });
}

/**
 * Attach a selected passage to the next question. A passage from the draft gets an
 * anchor, so an edit Claude proposes for it still lands on the right words later.
 */
export function attachQuote(source: Quote['source'], text: string, range?: { from: number; to: number }): void {
  const { editor, pendingQuote } = app();
  const trimmed = text.trim();
  if (!trimmed) return;
  let anchorId: string | undefined;
  if (editor) {
    let tr = editor.state.tr;
    if (pendingQuote?.anchorId) tr = removeAnchors(tr, [pendingQuote.anchorId]);
    if (source === 'draft' && range) {
      anchorId = newId('a');
      tr = addAnchor(tr, anchorId, range.from, range.to, 'quote');
    }
    editor.view.dispatch(tr);
  }
  app().set({ pendingQuote: { source, text: trimmed, anchorId } });
  openAssistant();
}

export function detachQuote(): void {
  const { editor, pendingQuote } = app();
  if (editor && pendingQuote?.anchorId) editor.view.dispatch(removeAnchors(editor.state.tr, [pendingQuote.anchorId]));
  app().set({ pendingQuote: null });
}

export function stop(): void {
  controller?.abort();
}

export function newChat(): void {
  stop();
  const { editor } = app();
  if (editor) editor.view.dispatch(clearAnchors(editor.state.tr));
  app().set({ thread: [], pendingQuote: null });
  saveThread();
}

function finish(replyId: string, text: string, quote: Quote | undefined, change: Partial<ChatMessage>): void {
  const proposals: Proposal[] = parseReply(text).proposals.map((parsed, index) => ({
    ...parsed,
    id: `${replyId}:${index}`,
    anchorId: quote?.source === 'draft' ? quote.anchorId : undefined,
    state: 'open',
  }));
  patchMessage(replyId, { text, proposals, status: undefined, ...change });
}

/** Send a question. The attached passage, the draft and the reference go with it. */
export async function ask(question: string): Promise<void> {
  const state = app();
  const text = question.trim();
  if (!text || state.asking) return;
  openAssistant();

  const quote = state.pendingQuote ?? undefined;
  const history = state.thread;
  // Once the question is on its way the passage no longer needs pointing out, only tracking.
  if (quote?.anchorId && state.editor) {
    const range = anchorRange(state.editor.state, quote.anchorId);
    if (range) state.editor.view.dispatch(addAnchor(state.editor.state.tr, quote.anchorId, range.from, range.to, 'held'));
  }
  const mine: ChatMessage = { id: newId('m'), role: 'user', text, quote, at: Date.now() };
  const reply: ChatMessage = { id: newId('m'), role: 'assistant', text: '', status: 'streaming', at: Date.now() };
  state.set({ thread: [...history, mine, reply], pendingQuote: null, asking: true });

  const sample = await capability('sample', 20_000);
  if (!sample) {
    state.set({ claude: false, asking: false });
    patchMessage(reply.id, { status: 'error', error: 'Claude is not available in this view. Open this page inside Claude to ask questions.' });
    return;
  }

  const record = activeRecord();
  const turns = buildTurns({
    question: text,
    quote,
    draftTitle: record?.title ?? '',
    draftMarkdown: state.editor ? toMarkdown(state.editor) : '',
    reference: state.layout.reference || state.references.length ? activeReference() : null,
    history,
  });

  controller = new AbortController();
  let latest = '';
  try {
    const result = await sample(turns, {
      cache: false,
      signal: controller.signal,
      modelTier: state.settings.tier,
      onText: ({ text: soFar }) => {
        latest = soFar;
        patchMessage(reply.id, { text: soFar });
      },
    });
    finish(reply.id, result.text, quote, result.truncated ? { status: 'stopped', error: 'The reply was cut short. Ask for less at a time.' } : {});
    app().set({ claude: true });
  } catch (caught) {
    const error = caught as SampleError;
    if (error.code === 'cancelled') {
      finish(reply.id, error.text ?? latest, quote, { status: 'stopped' });
    } else {
      // A refused reply is withdrawn; anything else that arrived may stay on screen.
      const kept = error.code === 'refused' ? '' : (error.text ?? latest);
      finish(reply.id, kept, quote, { status: 'error', error: failureCopy(error.code, error.reason) });
      if (PERMANENT.has(error.code)) app().set({ claude: false });
    }
  } finally {
    controller = null;
    app().set({ asking: false });
    saveThread();
  }
}

function setProposal(messageId: string, proposalId: string, state: ProposalState): void {
  app().set({
    thread: app().thread.map((message) =>
      message.id !== messageId
        ? message
        : { ...message, proposals: message.proposals?.map((p) => (p.id === proposalId ? { ...p, state } : p)) },
    ),
  });
  saveThread();
}

export function acceptProposal(messageId: string, proposal: Proposal): void {
  const { editor } = app();
  if (!editor) return;
  const done = applyProposal(editor, proposal);
  setProposal(messageId, proposal.id, done ? 'applied' : 'stale');
  if (!done) app().showToast('That passage is no longer in the draft, so nothing was changed.');
}

export function dismissProposal(messageId: string, proposal: Proposal): void {
  setProposal(messageId, proposal.id, 'dismissed');
}

export function locateProposal(proposal: Proposal): void {
  const { editor } = app();
  if (editor && !showPassage(editor, proposal)) app().showToast('That passage is no longer in the draft.');
}
