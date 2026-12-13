import { ArrowUp, Check, CircleAlert, Copy, Crosshair, MessageSquareText, Plus, Sparkles, Square, SquarePen, X } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { parseReply } from '../domain/proposals';
import type { ChatMessage, Proposal, Quote } from '../domain/types';
import { Markdown } from '../reference/Markdown';
import { changeSettings } from '../shell/desk';
import { app, useApp } from '../shell/store';
import { IconButton, MenuItem, MOD, Popover } from '../shell/ui';
import { draftActions, referenceActions, starterActions } from './prompt';
import { acceptProposal, ask, detachQuote, dismissProposal, locateProposal, newChat, stop } from './session';

const TIERS = [
  { value: 'quick', label: 'Fast', hint: 'Quick answers' },
  { value: 'default', label: 'Balanced', hint: 'Best for most questions' },
  { value: 'complex', label: 'Thorough', hint: 'Thinks longest' },
] as const;

function copyText(text: string) {
  navigator.clipboard.writeText(text).then(
    () => app().showToast('Copied.'),
    () => app().showToast('Copying is blocked here.'),
  );
}

function QuoteChip({ quote, onRemove }: { quote: Quote; onRemove?: () => void }) {
  return (
    <div className={`quote-chip from-${quote.source}`}>
      <span className="quote-source">{quote.source === 'draft' ? 'From your draft' : 'From the reference'}</span>
      <span className="quote-text">{quote.text}</span>
      {onRemove && (
        <IconButton label="Remove passage" onClick={onRemove}>
          <X size={13} />
        </IconButton>
      )}
    </div>
  );
}

const KIND_LABEL = { edit: 'Suggested edit', insert: 'Suggested addition', comment: 'Comment' } as const;

/** One change Claude proposed, with the buttons that decide what happens to it. */
function ProposalCard({ message, proposal, live }: { message: ChatMessage; proposal: Proposal; live: boolean }) {
  const original = proposal.find || (proposal.kind === 'edit' ? message.quote?.text : '') || '';
  const settled = proposal.state !== 'open';

  if (proposal.state === 'dismissed') {
    return <div className="proposal is-dismissed">{KIND_LABEL[proposal.kind]} dismissed</div>;
  }

  return (
    <div className={`proposal kind-${proposal.kind} ${settled ? `is-${proposal.state}` : ''}`}>
      <div className="proposal-head">
        <span className="proposal-kind">{KIND_LABEL[proposal.kind]}</span>
        {proposal.state === 'applied' && (
          <span className="proposal-state">
            <Check size={13} /> Applied
          </span>
        )}
        {proposal.state === 'stale' && <span className="proposal-state is-warning">Passage not found</span>}
      </div>
      {proposal.kind === 'comment' ? (
        <>
          <blockquote className="proposal-old">{proposal.find}</blockquote>
          <div className="prose proposal-note">
            <Markdown text={proposal.note} />
          </div>
        </>
      ) : (
        <>
          {proposal.kind === 'edit' && original && <div className="proposal-old is-struck">{original}</div>}
          {proposal.kind === 'insert' && proposal.find && <div className="proposal-after">After “{proposal.find}”</div>}
          <div className="prose proposal-new">
            <Markdown text={proposal.text} />
          </div>
          {proposal.note && <p className="proposal-why">{proposal.note}</p>}
        </>
      )}
      {!live && (
        <div className="proposal-actions">
          {proposal.kind !== 'comment' && proposal.state === 'open' && (
            <button type="button" className="button is-primary" onClick={() => acceptProposal(message.id, proposal)}>
              {proposal.kind === 'edit' ? 'Apply' : proposal.find ? 'Insert' : 'Insert at cursor'}
            </button>
          )}
          {(proposal.find || proposal.anchorId) && proposal.state !== 'stale' && (
            <button type="button" className="button" onClick={() => locateProposal(proposal)}>
              <Crosshair size={13} /> Show in draft
            </button>
          )}
          {proposal.kind !== 'comment' && (
            <IconButton label="Copy the new text" onClick={() => copyText(proposal.text)}>
              <Copy size={14} />
            </IconButton>
          )}
          {proposal.state === 'open' && (
            <button type="button" className="button is-quiet" onClick={() => dismissProposal(message.id, proposal)}>
              Dismiss
            </button>
          )}
          {proposal.state === 'applied' && <span className="proposal-hint">Undo with {MOD}+Z in the draft</span>}
        </div>
      )}
    </div>
  );
}

function Reply({ message }: { message: ChatMessage }) {
  const live = message.status === 'streaming';
  const parsed = useMemo(() => parseReply(message.text, live), [message.text, live]);
  // While the reply arrives, cards are drawn from the text; once it ends, from the stored proposals.
  const proposals: Proposal[] = live
    ? parsed.proposals.map((p, index) => ({ ...p, id: `${message.id}:${index}`, state: 'open' as const }))
    : (message.proposals ?? []);

  return (
    <div className="message from-claude">
      {live && !message.text && (
        <div className="thinking" role="status">
          <span className="thinking-dot" />
          Thinking…
        </div>
      )}
      {parsed.segments.map((segment, index) => {
        if (segment.type === 'text') {
          return (
            <div key={index} className="prose">
              <Markdown text={segment.text} />
            </div>
          );
        }
        if (segment.type === 'pending') {
          return (
            <div key={index} className="proposal is-pending" role="status">
              <span className="thinking-dot" />
              Writing a suggestion…
            </div>
          );
        }
        const proposal = proposals[segment.index];
        return proposal ? <ProposalCard key={index} message={message} proposal={proposal} live={live} /> : null;
      })}
      {message.status === 'stopped' && !message.error && <p className="message-status">Stopped.</p>}
      {message.error && (
        <p className={`message-status ${message.status === 'error' ? 'is-error' : ''}`}>
          <CircleAlert size={14} />
          {message.error}
        </p>
      )}
      {!live && message.text && (
        <div className="message-tools">
          <IconButton label="Copy reply" onClick={() => copyText(parsed.segments.map((s) => (s.type === 'text' ? s.text : '')).filter(Boolean).join('\n\n') || message.text)}>
            <Copy size={13} />
          </IconButton>
          <IconButton
            label="Insert reply into draft at the cursor"
            onClick={() => {
              const text = parsed.segments.map((s) => (s.type === 'text' ? s.text : '')).filter(Boolean).join('\n\n');
              if (text) acceptProposal(message.id, { id: `${message.id}:all`, kind: 'insert', find: '', text, note: '', state: 'open' });
            }}
          >
            <SquarePen size={13} />
          </IconButton>
        </div>
      )}
    </div>
  );
}

/** The conversation with Claude, which reads the draft and the reference along with each question. */
export function AssistantPane() {
  const thread = useApp((state) => state.thread);
  const pendingQuote = useApp((state) => state.pendingQuote);
  const asking = useApp((state) => state.asking);
  const claude = useApp((state) => state.claude);
  const tier = useApp((state) => state.settings.tier);
  const focusToken = useApp((state) => state.composerFocus);
  const [draft, setDraft] = useState('');
  const field = useRef<HTMLTextAreaElement>(null);
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    field.current?.focus();
  }, [focusToken]);

  useEffect(() => {
    const element = field.current;
    if (!element) return;
    element.style.height = 'auto';
    element.style.height = `${Math.min(element.scrollHeight, 180)}px`;
  }, [draft]);

  // Follow the reply as it grows.
  const last = thread.at(-1);
  useEffect(() => {
    end.current?.scrollIntoView({ block: 'end' });
  }, [thread.length, last?.text, last?.status]);

  const send = (question: string) => {
    if (!question.trim() || asking) return;
    setDraft('');
    void ask(question);
  };

  const quick = pendingQuote ? (pendingQuote.source === 'draft' ? draftActions : referenceActions) : null;
  const activeTier = TIERS.find((option) => option.value === tier) ?? TIERS[1];

  return (
    <section className="side-pane assistant-pane" aria-label="Claude">
      <header className="pane-head">
        <Sparkles size={16} className="pane-glyph is-claude" />
        <span className="pane-title is-static">Claude</span>
        <span className="pane-space" />
        <Popover
          placement="bottom-end"
          trigger={({ toggle, ref }) => (
            <button ref={ref} type="button" className="pane-select" onClick={toggle} title="How much Claude thinks before answering">
              {activeTier.label}
            </button>
          )}
        >
          {(close) =>
            TIERS.map((option) => (
              <MenuItem key={option.value} checked={option.value === tier} onClick={() => { changeSettings({ tier: option.value }); close(); }}>
                <span>{option.label}</span>
                <small>{option.hint}</small>
              </MenuItem>
            ))
          }
        </Popover>
        <IconButton label="New chat" onClick={newChat} disabled={!thread.length}>
          <Plus size={16} />
        </IconButton>
      </header>

      <div className="thread">
        {thread.length === 0 ? (
          <div className="thread-empty">
            <MessageSquareText size={22} />
            <h3>Ask while you write</h3>
            <p>Claude reads your draft and the reference with every question. Select a passage in either one to ask about it.</p>
            {claude !== false && (
              <div className="starter-list">
                {starterActions.map((action) => (
                  <button key={action.label} type="button" className="chip" onClick={() => send(action.question)}>
                    {action.label}
                  </button>
                ))}
              </div>
            )}
          </div>
        ) : (
          thread.map((message) =>
            message.role === 'user' ? (
              <div key={message.id} className="message from-writer">
                {message.quote && <QuoteChip quote={message.quote} />}
                <p>{message.text}</p>
              </div>
            ) : (
              <Reply key={message.id} message={message} />
            ),
          )
        )}
        <div ref={end} />
      </div>

      {claude === false ? (
        <p className="composer-off">
          <CircleAlert size={14} />
          Claude is not available in this view. Open the page inside Claude and allow it when asked.
        </p>
      ) : (
        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault();
            send(draft);
          }}
        >
          {pendingQuote && <QuoteChip quote={pendingQuote} onRemove={detachQuote} />}
          {quick && !draft && (
            <div className="quick-row">
              {quick.map((action) => (
                <button key={action.label} type="button" className="chip is-small" onClick={() => send(action.question)} disabled={asking}>
                  {action.label}
                </button>
              ))}
            </div>
          )}
          <div className="composer-row">
            <textarea
              ref={field}
              id="claude-question"
              rows={1}
              placeholder={pendingQuote ? 'Ask about this passage' : 'Ask about your draft or the reference'}
              aria-label="Question for Claude"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                  event.preventDefault();
                  send(draft);
                }
              }}
            />
            {asking ? (
              <button type="button" className="send-button is-stop" onClick={stop} title="Stop" aria-label="Stop">
                <Square size={14} />
              </button>
            ) : (
              <button type="submit" className="send-button" disabled={!draft.trim()} title="Send (Enter)" aria-label="Send">
                <ArrowUp size={16} />
              </button>
            )}
          </div>
        </form>
      )}
    </section>
  );
}
