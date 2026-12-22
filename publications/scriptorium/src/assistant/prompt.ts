import type { SampleMessage } from '../platform/claude';
import type { ChatMessage, Quote, Reference } from '../domain/types';

/** Room left for earlier turns once the rules, reference and draft are in. */
const HISTORY_BUDGET = 60_000;
/** The platform accepts 256 KiB of text per request; stay clear of it. */
const REQUEST_BUDGET = 230_000;

function rules(reference: Reference | null): string {
  const about = reference
    ? `Beside the draft the writer keeps a reference text open: “${reference.title}” (${reference.origin}). You are given both with every question.`
    : 'You are given the draft with every question.';
  return `You are the writing assistant inside Scriptorium, a writing app. The writer is drafting their own essay. ${about}

How to help
- Answer the question asked, briefly and concretely. The writer is in the middle of writing; a short answer they can use beats a long one.
- The essay is theirs. Coach, question, check and suggest. Do not rewrite more than they ask for, and do not swap their argument for the reference's.
- Treat the reference as a source to check and learn from, not as text to copy. When you draw on it, name the section or the note number so the writer can find the place. When the reference itself marks a claim as uncertain, unproven or failed, say so.
- If the answer is in neither the draft nor the reference, say that plainly. Never invent a source, a quotation or a figure.
- Write in Markdown. No preamble and no closing summary.

Proposing changes to the draft
When a concrete change would help, or the writer asks for one, put it in one of the blocks below. The app shows each block as a card the writer can apply or dismiss. Nothing in the draft changes until they choose.

<edit>
<find>the exact passage in the draft to replace</find>
<replace>the new passage, in Markdown</replace>
<why>one short line</why>
</edit>

When the writer attached a passage from their draft and you are rewriting that passage, leave <find> out. The edit then replaces the attached passage.

<insert>
<after>an exact passage in the draft that the new text should follow</after>
<text>the new text, in Markdown</text>
<why>one short line</why>
</insert>

Leave <after> out to insert at the writer's cursor.

<comment>
<quote>the exact passage in the draft the remark is about</quote>
<note>the remark</note>
</comment>

For <find>, <after> and <quote>, copy the words exactly as they stand in the draft, without Markdown markers, and keep them short: one sentence or less, enough to be unique. Blocks are only for the draft, never for the reference. A plain answer needs no blocks.`;
}

function referenceText(reference: Reference): string {
  const notes = reference.notes.length
    ? `\n\nNOTES TO THE REFERENCE\n${reference.notes.map((note) => `${note.number}. ${note.markdown}`).join('\n')}`
    : '';
  return `REFERENCE: “${reference.title}” (${reference.origin}). Note markers look like [^7].\n\n${reference.markdown}${notes}`;
}

function quoteText(quote: Quote | undefined): string {
  if (!quote) return '';
  const from = quote.source === 'draft' ? 'the draft' : 'the reference';
  return `PASSAGE THE WRITER ATTACHED (from ${from}):\n"""\n${quote.text}\n"""\n\n`;
}

export interface Ask {
  question: string;
  quote?: Quote;
  draftTitle: string;
  draftMarkdown: string;
  reference: Reference | null;
  history: ChatMessage[];
}

/**
 * The turns sent to Claude for one question. Claude remembers nothing between
 * requests, so every request carries the rules, the reference, the earlier exchange
 * and the draft as it stands now. The unchanging part comes first.
 */
export function buildTurns(ask: Ask): SampleMessage[] {
  const opening = ask.reference ? `${rules(ask.reference)}\n\n${referenceText(ask.reference)}` : rules(null);
  const draft = ask.draftMarkdown.trim()
    ? `THE DRAFT AS IT STANDS NOW, titled “${ask.draftTitle || 'Untitled'}”:\n\n${ask.draftMarkdown}`
    : `THE DRAFT, titled “${ask.draftTitle || 'Untitled'}”, is still empty.`;
  const closing = `${draft}\n\n${quoteText(ask.quote)}QUESTION: ${ask.question}`;

  // Earlier turns, newest kept first, until the budget for them is spent.
  const earlier: SampleMessage[] = [];
  let spent = 0;
  const room = Math.min(HISTORY_BUDGET, REQUEST_BUDGET - opening.length - closing.length);
  for (const message of [...ask.history].reverse()) {
    if (message.status === 'error' || !message.text.trim()) continue;
    const content = message.role === 'user' ? `${quoteText(message.quote)}QUESTION: ${message.text}` : message.text;
    if (spent + content.length > room) break;
    spent += content.length;
    earlier.unshift({ role: message.role, content });
  }
  // The exchange must open on a writer's turn.
  while (earlier.length && earlier[0].role !== 'user') earlier.shift();

  return [{ role: 'user', content: opening }, ...earlier, { role: 'user', content: closing }];
}

/** What to tell the writer for each way a request can fail. */
export function failureCopy(code: string, reason?: string): string {
  switch (code) {
    case 'not_granted':
      return 'Claude is not allowed on this page. Reload and choose Allow when asked.';
    case 'sampling_disabled':
    case 'not_declared':
    case 'capability_disabled':
    case 'capability_removed':
      return 'Claude is not available in this view.';
    case 'rate_limited':
      return reason === 'usage_limit'
        ? 'You have reached your Claude usage limit. Try again later.'
        : 'Too many requests at once. Wait a moment, then ask again.';
    case 'session_expired':
      return 'Your session has expired. Sign in again, then ask again.';
    case 'refused':
      return 'Claude declined to answer that. Try asking it another way.';
    case 'empty_completion':
      return 'Claude returned nothing. Try a simpler question.';
    case 'prompt_too_large':
      return 'The draft and reference together are too long to send. Start a new chat and ask about a selected passage.';
    default:
      return 'The connection dropped before Claude finished. Ask again.';
  }
}

export interface QuickAction {
  label: string;
  question: string;
}

/** One-click requests about a passage selected in the draft. */
export const draftActions: QuickAction[] = [
  { label: 'Improve', question: 'Improve the attached passage: clearer and tighter, with the same meaning and voice. Propose it as an edit.' },
  { label: 'Shorten', question: 'Make the attached passage shorter without losing its point. Propose it as an edit.' },
  { label: 'Fix grammar', question: 'Fix grammar, spelling and punctuation in the attached passage and change nothing else. Propose it as an edit, or say that it needs none.' },
  { label: 'Critique', question: 'What is weak or unclear in the attached passage? Be specific. Do not rewrite it yet.' },
  { label: 'Check against reference', question: 'Does the reference support what the attached passage says? Point to the section or note, and flag anything it contradicts or marks as uncertain.' },
];

/** One-click requests about a passage selected in the reference. */
export const referenceActions: QuickAction[] = [
  { label: 'Explain', question: 'Explain the attached passage from the reference in plain terms.' },
  { label: 'Find its sources', question: 'What does the reference cite for the attached passage? Give the note numbers and say what each source is.' },
  { label: 'How could I use this?', question: 'How could I make this point in my own essay, in my own words? Suggest an angle, not finished prose.' },
];

/** Requests about the whole draft, offered when the conversation is empty. */
export const starterActions: QuickAction[] = [
  { label: 'Review my draft', question: 'Review the draft so far. Leave comments on the passages that most need work, six at most, then two sentences on the overall shape.' },
  { label: 'What am I missing?', question: 'Compare my draft with the reference. Which of its main points have I not covered yet? List them with the section each comes from.' },
  { label: 'Check my facts', question: 'Check the factual claims in my draft against the reference. Comment on any that the reference contradicts, qualifies or does not support.' },
  { label: 'Suggest an outline', question: 'Suggest an outline for my essay from what I have written so far and what the reference covers: headings with one line each.' },
];
