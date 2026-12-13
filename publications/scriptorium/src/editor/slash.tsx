import { type Editor, Extension, type Range } from '@tiptap/core';
import { ReactRenderer } from '@tiptap/react';
import Suggestion, { type SuggestionKeyDownProps, type SuggestionProps } from '@tiptap/suggestion';
import {
  Asterisk,
  Heading1,
  Heading2,
  Heading3,
  Image as ImageIcon,
  List,
  ListOrdered,
  ListTodo,
  type LucideIcon,
  Minus,
  Pilcrow,
  Sparkles,
  SquareCode,
  Table as TableIcon,
  TextQuote,
} from 'lucide-react';
import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from 'react';

/** What the editor asks its host to do for commands that need more than the editor. */
export interface SlashHost {
  askClaude(): void;
  insertImage(): void;
}

interface SlashItem {
  group: 'Text' | 'Insert' | 'Claude';
  title: string;
  hint: string;
  keywords: string;
  icon: LucideIcon;
  run(editor: Editor, range: Range, host: SlashHost): void;
}

const ITEMS: SlashItem[] = [
  { group: 'Text', title: 'Text', hint: 'Plain paragraph', keywords: 'paragraph body normal', icon: Pilcrow,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setParagraph().run() },
  { group: 'Text', title: 'Heading 1', hint: 'Section title', keywords: 'h1 title large', icon: Heading1,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setHeading({ level: 1 }).run() },
  { group: 'Text', title: 'Heading 2', hint: 'Subsection', keywords: 'h2 subtitle medium', icon: Heading2,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setHeading({ level: 2 }).run() },
  { group: 'Text', title: 'Heading 3', hint: 'Minor heading', keywords: 'h3 small', icon: Heading3,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setHeading({ level: 3 }).run() },
  { group: 'Text', title: 'Bulleted list', hint: 'Simple list', keywords: 'ul unordered bullets', icon: List,
    run: (editor, range) => editor.chain().focus().deleteRange(range).toggleBulletList().run() },
  { group: 'Text', title: 'Numbered list', hint: 'Ordered steps', keywords: 'ol ordered numbers', icon: ListOrdered,
    run: (editor, range) => editor.chain().focus().deleteRange(range).toggleOrderedList().run() },
  { group: 'Text', title: 'To-do list', hint: 'Checkboxes', keywords: 'task todo check', icon: ListTodo,
    run: (editor, range) => editor.chain().focus().deleteRange(range).toggleTaskList().run() },
  { group: 'Text', title: 'Quote', hint: 'Set a passage apart', keywords: 'blockquote citation', icon: TextQuote,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setBlockquote().run() },
  { group: 'Insert', title: 'Footnote', hint: 'Numbered note for a source', keywords: 'note citation reference source', icon: Asterisk,
    run: (editor, range) => editor.chain().focus().deleteRange(range).insertFootnote().run() },
  { group: 'Insert', title: 'Image', hint: 'From your computer', keywords: 'picture photo figure', icon: ImageIcon,
    run: (editor, range, host) => { editor.chain().focus().deleteRange(range).run(); host.insertImage(); } },
  { group: 'Insert', title: 'Table', hint: 'Three columns to start', keywords: 'grid rows columns', icon: TableIcon,
    run: (editor, range) => editor.chain().focus().deleteRange(range).insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run() },
  { group: 'Insert', title: 'Divider', hint: 'Line between sections', keywords: 'hr rule separator', icon: Minus,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setHorizontalRule().run() },
  { group: 'Insert', title: 'Code block', hint: 'Fixed-width text', keywords: 'pre monospace', icon: SquareCode,
    run: (editor, range) => editor.chain().focus().deleteRange(range).setCodeBlock().run() },
  { group: 'Claude', title: 'Ask Claude', hint: 'About your draft or the reference', keywords: 'ai assistant question help', icon: Sparkles,
    run: (editor, range, host) => { editor.chain().focus().deleteRange(range).run(); host.askClaude(); } },
];

function matching(query: string): SlashItem[] {
  const needle = query.trim().toLowerCase();
  if (!needle) return ITEMS;
  return ITEMS.filter((item) => `${item.title} ${item.keywords}`.toLowerCase().includes(needle));
}

interface MenuHandle {
  onKeyDown(event: KeyboardEvent): boolean;
}

const SlashMenu = forwardRef<MenuHandle, SuggestionProps<SlashItem, SlashItem>>(function SlashMenu({ items, command, query }, ref) {
  const [selected, setSelected] = useState(0);
  const list = useRef<HTMLDivElement>(null);

  useEffect(() => setSelected(0), [items]);
  useEffect(() => {
    list.current?.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: 'nearest' });
  }, [selected]);

  useImperativeHandle(ref, () => ({
    onKeyDown(event) {
      if (!items.length) return false;
      if (event.key === 'ArrowDown') setSelected((index) => (index + 1) % items.length);
      else if (event.key === 'ArrowUp') setSelected((index) => (index - 1 + items.length) % items.length);
      else if (event.key === 'Enter' || event.key === 'Tab') command(items[selected]);
      else return false;
      return true;
    },
  }));

  if (!items.length) {
    // Once the writer has typed on past a slash that was just a slash, stay out of the way.
    if (query.includes(' ') || query.length > 14) return null;
    return (
      <div className="menu slash-menu">
        <div className="menu-empty">No matching block</div>
      </div>
    );
  }

  return (
    <div className="menu slash-menu" role="listbox" aria-label="Insert a block" ref={list}>
      {items.map((item, index) => (
        <div key={item.title}>
          {(index === 0 || items[index - 1].group !== item.group) && <div className="menu-label">{item.group}</div>}
          <button
            type="button"
            role="option"
            aria-selected={index === selected}
            className="menu-item"
            onMouseEnter={() => setSelected(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => command(item)}
          >
            <span className="menu-icon">
              <item.icon size={16} />
            </span>
            <span className="menu-text">
              <span>{item.title}</span>
              <small>{item.hint}</small>
            </span>
          </button>
        </div>
      ))}
    </div>
  );
});

/** Typing "/" opens a menu of blocks to insert, filtered as the writer keeps typing. */
export const SlashCommand = Extension.create<{ host: SlashHost }>({
  name: 'slashCommand',

  addOptions() {
    return { host: { askClaude: () => undefined, insertImage: () => undefined } };
  },

  addProseMirrorPlugins() {
    const host = this.options.host;
    return [
      Suggestion<SlashItem, SlashItem>({
        editor: this.editor,
        char: '/',
        // Block names have spaces in them ("heading 2", "to-do list").
        allowSpaces: true,
        items: ({ query }) => matching(query),
        command: ({ editor, range, props }) => props.run(editor, range, host),
        allow: ({ editor }) => !editor.isActive('codeBlock'),
        render: () => {
          let renderer: ReactRenderer<MenuHandle, SuggestionProps<SlashItem, SlashItem>> | undefined;
          let unmount: (() => void) | undefined;
          return {
            onStart(props) {
              renderer = new ReactRenderer(SlashMenu, { props, editor: props.editor });
              unmount = props.mount(renderer.element as HTMLElement);
            },
            onUpdate(props) {
              renderer?.updateProps(props);
            },
            onKeyDown(props: SuggestionKeyDownProps) {
              return renderer?.ref?.onKeyDown(props.event) ?? false;
            },
            onExit() {
              unmount?.();
              renderer?.destroy();
              renderer = undefined;
            },
          };
        },
      }),
    ];
  },
});
