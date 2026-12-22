import { type Editor, isTextSelection } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { BubbleMenu } from '@tiptap/react/menus';
import { Bold, ChevronDown, Highlighter, Italic, Link as LinkIcon, Sparkles, Underline } from 'lucide-react';
import { draftActions } from '../assistant/prompt';
import { ask, attachQuote } from '../assistant/session';
import { IconButton, MenuItem, MOD, Popover } from '../shell/ui';
import { useApp } from '../shell/store';
import { HIGHLIGHTS } from './Toolbar';

/** The text the writer has selected in the draft, with its place in the document. */
export function draftSelection(editor: Editor): { text: string; from: number; to: number } | null {
  const { from, to, empty } = editor.state.selection;
  if (empty) return null;
  const text = editor.state.doc.textBetween(from, to, '\n\n', '').trim();
  return text ? { text, from, to } : null;
}

/** Attach the current draft selection to the Claude box. Returns false when nothing is selected. */
export function askAboutSelection(editor: Editor): boolean {
  const selection = draftSelection(editor);
  if (!selection) return false;
  attachQuote('draft', selection.text, selection);
  return true;
}

/** The small bar that appears over selected text: ask Claude first, then the common formats. */
export function SelectionBubble({ editor, onLink, hidden }: { editor: Editor; onLink(): void; hidden: boolean }) {
  const claude = useApp((state) => state.claude);
  const marks = useEditorState({
    editor,
    selector: ({ editor: e }) => ({
      bold: e.isActive('bold'),
      italic: e.isActive('italic'),
      underline: e.isActive('underline'),
      link: e.isActive('link'),
      highlight: e.isActive('highlight'),
    }),
  });
  const chain = () => editor.chain().focus();

  return (
    <BubbleMenu
      editor={editor}
      className="bubble"
      options={{ placement: 'top', offset: 8, flip: true, shift: { padding: 8 } }}
      shouldShow={({ editor: e, state, from, to }) =>
        !hidden && e.isEditable && from !== to && isTextSelection(state.selection) && !e.isActive('codeBlock') && state.doc.textBetween(from, to).trim().length > 0
      }
    >
      {claude !== false && (
        <>
          <button type="button" className="bubble-ask" title={`Ask Claude about this (${MOD}+J)`} onMouseDown={(e) => e.preventDefault()} onClick={() => askAboutSelection(editor)}>
            <Sparkles size={14} />
            <span>Ask Claude</span>
          </button>
          <Popover
            placement="bottom-start"
            trigger={({ toggle, ref }) => (
              <IconButton ref={ref} label="Quick requests" className="bubble-more" onClick={toggle}>
                <ChevronDown size={14} />
              </IconButton>
            )}
          >
            {(close) =>
              draftActions.map((action) => (
                <MenuItem
                  key={action.label}
                  onMouseDown={(e) => e.preventDefault()}
                  onClick={() => {
                    close();
                    if (askAboutSelection(editor)) void ask(action.question);
                  }}
                >
                  {action.label}
                </MenuItem>
              ))
            }
          </Popover>
          <span className="toolbar-rule" />
        </>
      )}
      <IconButton label="Bold" active={marks.bold} onClick={() => chain().toggleBold().run()}>
        <Bold size={15} />
      </IconButton>
      <IconButton label="Italic" active={marks.italic} onClick={() => chain().toggleItalic().run()}>
        <Italic size={15} />
      </IconButton>
      <IconButton label="Underline" active={marks.underline} onClick={() => chain().toggleUnderline().run()}>
        <Underline size={15} />
      </IconButton>
      <IconButton label="Link" active={marks.link} onClick={onLink}>
        <LinkIcon size={15} />
      </IconButton>
      <IconButton
        label="Highlight"
        active={marks.highlight}
        onClick={() => (marks.highlight ? chain().unsetHighlight().run() : chain().setHighlight({ color: HIGHLIGHTS[1].value }).run())}
      >
        <Highlighter size={15} />
      </IconButton>
    </BubbleMenu>
  );
}
