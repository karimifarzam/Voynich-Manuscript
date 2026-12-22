import type { Editor } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { Fragment } from 'react';
import {
  AlignCenter,
  AlignJustify,
  AlignLeft,
  AlignRight,
  Asterisk,
  Baseline,
  Bold,
  ChevronDown,
  Ellipsis,
  Highlighter,
  Image as ImageIcon,
  IndentDecrease,
  IndentIncrease,
  Italic,
  Link as LinkIcon,
  List,
  ListOrdered,
  ListTodo,
  type LucideIcon,
  Minus,
  Redo2,
  RemoveFormatting,
  Strikethrough,
  Subscript as SubscriptIcon,
  Superscript as SuperscriptIcon,
  Table as TableIcon,
  Underline,
  Undo2,
} from 'lucide-react';
import { IconButton, MenuItem, MOD, Popover } from '../shell/ui';

/** Ink colours that stay readable on both the light and the dark page. */
export const TEXT_COLORS = [
  { name: 'Default', value: '' },
  { name: 'Grey', value: '#7d8783' },
  { name: 'Brown', value: '#9a6a3f' },
  { name: 'Red', value: '#c8483e' },
  { name: 'Orange', value: '#cf7a25' },
  { name: 'Green', value: '#2f8f6f' },
  { name: 'Blue', value: '#3b78c4' },
  { name: 'Purple', value: '#8a5cc2' },
];

/** Highlighter colours, translucent so text keeps its own colour in either theme. */
export const HIGHLIGHTS = [
  { name: 'None', value: '' },
  { name: 'Yellow', value: 'rgba(250, 204, 21, 0.38)' },
  { name: 'Green', value: 'rgba(74, 190, 140, 0.32)' },
  { name: 'Blue', value: 'rgba(96, 165, 250, 0.32)' },
  { name: 'Pink', value: 'rgba(244, 114, 182, 0.32)' },
  { name: 'Orange', value: 'rgba(251, 146, 60, 0.36)' },
];

const STYLES = [
  { label: 'Text', test: (e: Editor) => e.isActive('paragraph'), run: (e: Editor) => e.chain().focus().setParagraph().run() },
  { label: 'Heading 1', test: (e: Editor) => e.isActive('heading', { level: 1 }), run: (e: Editor) => e.chain().focus().setHeading({ level: 1 }).run() },
  { label: 'Heading 2', test: (e: Editor) => e.isActive('heading', { level: 2 }), run: (e: Editor) => e.chain().focus().setHeading({ level: 2 }).run() },
  { label: 'Heading 3', test: (e: Editor) => e.isActive('heading', { level: 3 }), run: (e: Editor) => e.chain().focus().setHeading({ level: 3 }).run() },
  { label: 'Quote', test: (e: Editor) => e.isActive('blockquote'), run: (e: Editor) => e.chain().focus().toggleBlockquote().run() },
  { label: 'Code', test: (e: Editor) => e.isActive('codeBlock'), run: (e: Editor) => e.chain().focus().toggleCodeBlock().run() },
];

function styleLabel(editor: Editor): string {
  if (editor.isActive('codeBlock')) return 'Code';
  if (editor.isActive('blockquote')) return 'Quote';
  for (const level of [1, 2, 3]) if (editor.isActive('heading', { level })) return `Heading ${level}`;
  return 'Text';
}

function Swatches({ colors, onPick, kind }: { colors: { name: string; value: string }[]; onPick(value: string): void; kind: 'text' | 'fill' }) {
  return (
    <div className="swatches" role="group">
      {colors.map((color) => (
        <button
          key={color.name}
          type="button"
          className={`swatch swatch-${kind} ${color.value ? '' : 'is-none'}`}
          style={kind === 'text' ? { color: color.value || undefined } : { background: color.value || undefined }}
          title={color.name}
          aria-label={color.name}
          onMouseDown={(event) => event.preventDefault()}
          onClick={() => onPick(color.value)}
        >
          {kind === 'text' ? 'A' : ''}
        </button>
      ))}
    </div>
  );
}

const ALIGNMENTS = [
  { value: 'left', label: 'Align left', icon: AlignLeft },
  { value: 'center', label: 'Centre', icon: AlignCenter },
  { value: 'right', label: 'Align right', icon: AlignRight },
  { value: 'justify', label: 'Justify', icon: AlignJustify },
] as const;

interface Extra {
  label: string;
  hint?: string;
  icon: LucideIcon;
  run(): void;
  active?: boolean;
  disabled?: boolean;
  startsGroup?: boolean;
}

/** What can be done to a table, or the tables that can be inserted when the cursor is not in one. */
function TableMenu({ editor, inTable, close }: { editor: Editor; inTable: boolean; close(): void }) {
  const chain = () => editor.chain().focus();
  const item = (label: string, run: () => boolean, danger = false) => (
    <MenuItem key={label} danger={danger} onMouseDown={(event) => event.preventDefault()} onClick={() => { run(); close(); }}>
      {label}
    </MenuItem>
  );
  return inTable ? (
    <>
      {item('Insert row above', () => chain().addRowBefore().run())}
      {item('Insert row below', () => chain().addRowAfter().run())}
      {item('Insert column left', () => chain().addColumnBefore().run())}
      {item('Insert column right', () => chain().addColumnAfter().run())}
      <div className="menu-rule" />
      {item('Toggle header row', () => chain().toggleHeaderRow().run())}
      {item('Delete row', () => chain().deleteRow().run())}
      {item('Delete column', () => chain().deleteColumn().run())}
      {item('Delete table', () => chain().deleteTable().run(), true)}
    </>
  ) : (
    <>
      {item('Insert 3 × 3 table', () => chain().insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run())}
      {item('Insert 2 × 4 table', () => chain().insertTable({ rows: 4, cols: 2, withHeaderRow: true }).run())}
    </>
  );
}

/** The formatting bar above the page: the controls a word processor keeps in view. */
export function Toolbar({ editor, onLink, onImage }: { editor: Editor; onLink(): void; onImage(): void }) {
  const state = useEditorState({
    editor,
    selector: ({ editor: e }) => ({
      style: styleLabel(e),
      bold: e.isActive('bold'),
      italic: e.isActive('italic'),
      underline: e.isActive('underline'),
      strike: e.isActive('strike'),
      superscript: e.isActive('superscript'),
      subscript: e.isActive('subscript'),
      link: e.isActive('link'),
      highlight: e.isActive('highlight'),
      align: (['center', 'right', 'justify'] as const).find((value) => e.isActive({ textAlign: value })) ?? 'left',
      bullet: e.isActive('bulletList'),
      ordered: e.isActive('orderedList'),
      task: e.isActive('taskList'),
      inTable: e.isActive('table'),
      canUndo: e.can().undo(),
      canRedo: e.can().redo(),
      canSink: e.can().sinkListItem('listItem') || e.can().sinkListItem('taskItem'),
      canLift: e.can().liftListItem('listItem') || e.can().liftListItem('taskItem'),
    }),
  });
  const chain = () => editor.chain().focus();
  const sink = () => (editor.can().sinkListItem('taskItem') ? chain().sinkListItem('taskItem').run() : chain().sinkListItem('listItem').run());
  const lift = () => (editor.can().liftListItem('taskItem') ? chain().liftListItem('taskItem').run() : chain().liftListItem('listItem').run());

  const extras: Extra[] = [
    { label: 'Indent less', hint: 'Shift+Tab', icon: IndentDecrease, run: lift, disabled: !state.canLift, startsGroup: true },
    { label: 'Indent more', hint: 'Tab', icon: IndentIncrease, run: sink, disabled: !state.canSink },
    { label: 'Picture', icon: ImageIcon, run: onImage, startsGroup: true },
    { label: 'Table', icon: TableIcon, run: () => undefined },
    { label: 'Divider', icon: Minus, run: () => chain().setHorizontalRule().run() },
    { label: 'Superscript', icon: SuperscriptIcon, run: () => chain().toggleSuperscript().run(), active: state.superscript, startsGroup: true },
    { label: 'Subscript', icon: SubscriptIcon, run: () => chain().toggleSubscript().run(), active: state.subscript },
    { label: 'Clear formatting', icon: RemoveFormatting, run: () => chain().unsetAllMarks().clearNodes().run() },
  ];

  return (
    <div className="toolbar" role="toolbar" aria-label="Formatting">
      <IconButton label={`Undo (${MOD}+Z)`} disabled={!state.canUndo} onClick={() => chain().undo().run()}>
        <Undo2 size={16} />
      </IconButton>
      <IconButton label={`Redo (${MOD}+Shift+Z)`} disabled={!state.canRedo} onClick={() => chain().redo().run()}>
        <Redo2 size={16} />
      </IconButton>
      <span className="toolbar-rule" />

      <Popover
        trigger={({ toggle, ref }) => (
          <button ref={ref} type="button" className="toolbar-select" title="Paragraph style" onMouseDown={(e) => e.preventDefault()} onClick={toggle}>
            <span>{state.style}</span>
            <ChevronDown size={14} />
          </button>
        )}
      >
        {(close) =>
          STYLES.map((style) => (
            <MenuItem key={style.label} checked={style.test(editor)} onMouseDown={(e) => e.preventDefault()} onClick={() => { style.run(editor); close(); }}>
              <span className={`style-sample style-${style.label.toLowerCase().replace(' ', '-')}`}>{style.label}</span>
            </MenuItem>
          ))
        }
      </Popover>
      <span className="toolbar-rule" />

      <IconButton label={`Bold (${MOD}+B)`} active={state.bold} onClick={() => chain().toggleBold().run()}>
        <Bold size={16} />
      </IconButton>
      <IconButton label={`Italic (${MOD}+I)`} active={state.italic} onClick={() => chain().toggleItalic().run()}>
        <Italic size={16} />
      </IconButton>
      <IconButton label={`Underline (${MOD}+U)`} active={state.underline} onClick={() => chain().toggleUnderline().run()}>
        <Underline size={16} />
      </IconButton>
      <IconButton label="Strikethrough" active={state.strike} onClick={() => chain().toggleStrike().run()}>
        <Strikethrough size={16} />
      </IconButton>
      <Popover
        trigger={({ toggle, ref }) => (
          <IconButton ref={ref} label="Text colour" onClick={toggle}>
            <Baseline size={16} />
          </IconButton>
        )}
        className="menu menu-pad"
      >
        {(close) => (
          <>
            <div className="menu-label">Text colour</div>
            <Swatches kind="text" colors={TEXT_COLORS} onPick={(value) => { if (value) chain().setColor(value).run(); else chain().unsetColor().run(); close(); }} />
          </>
        )}
      </Popover>
      <Popover
        trigger={({ toggle, ref }) => (
          <IconButton ref={ref} label="Highlight" active={state.highlight} onClick={toggle}>
            <Highlighter size={16} />
          </IconButton>
        )}
        className="menu menu-pad"
      >
        {(close) => (
          <>
            <div className="menu-label">Highlight</div>
            <Swatches kind="fill" colors={HIGHLIGHTS} onPick={(value) => { if (value) chain().setHighlight({ color: value }).run(); else chain().unsetHighlight().run(); close(); }} />
          </>
        )}
      </Popover>
      <IconButton label={`Link (${MOD}+K)`} active={state.link} onClick={onLink}>
        <LinkIcon size={16} />
      </IconButton>
      <span className="toolbar-rule" />

      <Popover
        trigger={({ toggle, ref }) => {
          const Current = ALIGNMENTS.find((option) => option.value === state.align)?.icon ?? AlignLeft;
          return (
            <IconButton ref={ref} label="Alignment" onClick={toggle}>
              <Current size={16} />
            </IconButton>
          );
        }}
      >
        {(close) =>
          ALIGNMENTS.map((option) => (
            <MenuItem
              key={option.value}
              icon={<option.icon size={15} />}
              checked={state.align === option.value}
              onMouseDown={(event) => event.preventDefault()}
              onClick={() => { chain().setTextAlign(option.value).run(); close(); }}
            >
              {option.label}
            </MenuItem>
          ))
        }
      </Popover>
      <span className="toolbar-rule" />

      <IconButton label="Bulleted list" active={state.bullet} onClick={() => chain().toggleBulletList().run()}>
        <List size={16} />
      </IconButton>
      <IconButton label="Numbered list" active={state.ordered} onClick={() => chain().toggleOrderedList().run()}>
        <ListOrdered size={16} />
      </IconButton>
      <IconButton label="To-do list" active={state.task} onClick={() => chain().toggleTaskList().run()}>
        <ListTodo size={16} />
      </IconButton>
      <span className="toolbar-rule" />
      <IconButton label={`Footnote (${MOD}+Alt+F)`} onClick={() => chain().insertFootnote().run()}>
        <Asterisk size={16} />
      </IconButton>

      {/* The rest sits in the bar when there is room, and behind one button when there is not. */}
      <span className="toolbar-extra">
        {extras.map((extra) => (
          <Fragment key={extra.label}>
            {extra.startsGroup && <span className="toolbar-rule" />}
            {extra.label === 'Table' ? (
              <Popover
                trigger={({ toggle, ref }) => (
                  <IconButton ref={ref} label="Table" active={state.inTable} onClick={toggle}>
                    <TableIcon size={16} />
                  </IconButton>
                )}
              >
                {(close) => <TableMenu editor={editor} inTable={state.inTable} close={close} />}
              </Popover>
            ) : (
              <IconButton label={extra.hint ? `${extra.label} (${extra.hint})` : extra.label} active={extra.active} disabled={extra.disabled} onClick={extra.run}>
                <extra.icon size={16} />
              </IconButton>
            )}
          </Fragment>
        ))}
      </span>
      <span className="toolbar-more">
        <span className="toolbar-rule" />
        <Popover
          placement="bottom-end"
          trigger={({ toggle, ref }) => (
            <IconButton ref={ref} label="More formatting" onClick={toggle}>
              <Ellipsis size={16} />
            </IconButton>
          )}
        >
          {(close) => (
            <>
              {extras
                .filter((extra) => extra.label !== 'Table')
                .map((extra) => (
                  <MenuItem
                    key={extra.label}
                    icon={<extra.icon size={15} />}
                    hint={extra.hint}
                    checked={extra.active}
                    disabled={extra.disabled}
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => { extra.run(); close(); }}
                  >
                    {extra.label}
                  </MenuItem>
                ))}
              <div className="menu-rule" />
              <div className="menu-label">Table</div>
              <TableMenu editor={editor} inTable={state.inTable} close={close} />
            </>
          )}
        </Popover>
      </span>
    </div>
  );
}
