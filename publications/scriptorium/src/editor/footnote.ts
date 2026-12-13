import { mergeAttributes, Node } from '@tiptap/core';
import { newId } from '../domain/types';

declare module '@tiptap/core' {
  interface Commands<ReturnType> {
    footnote: {
      /** Put a footnote marker at the cursor. Its text is edited in the notes under the page. */
      insertFootnote: (text?: string) => ReturnType;
    };
  }
  interface Storage {
    footnote: { justInserted: string | null };
  }
}

/**
 * A footnote: a numbered marker in the running text that carries its own note.
 * The number is not stored. It is counted from the marker's place in the document,
 * so notes renumber themselves when text moves.
 */
export const Footnote = Node.create({
  name: 'footnote',
  group: 'inline',
  inline: true,
  atom: true,
  selectable: true,

  addStorage() {
    return { justInserted: null as string | null };
  },

  addAttributes() {
    return {
      id: {
        default: null,
        parseHTML: (element) => element.getAttribute('data-id') || newId('n'),
        renderHTML: (attributes) => ({ 'data-id': attributes.id }),
      },
      text: {
        default: '',
        parseHTML: (element) => element.getAttribute('data-footnote') ?? '',
        renderHTML: (attributes) => ({ 'data-footnote': attributes.text }),
      },
    };
  },

  parseHTML() {
    return [{ tag: 'sup[data-footnote]' }];
  },

  renderHTML({ HTMLAttributes }) {
    return ['sup', mergeAttributes(HTMLAttributes, { class: 'footnote-ref' })];
  },

  renderText() {
    return '';
  },

  // The number is filled in by `draftMarkdown`, which numbers the notes before serializing.
  renderMarkdown(node: { attrs?: Record<string, unknown> }) {
    return `[^${node.attrs?.number ?? 'note'}]`;
  },

  addCommands() {
    return {
      insertFootnote:
        (text = '') =>
        ({ chain }) => {
          const id = newId('n');
          this.storage.justInserted = id;
          return chain().insertContent({ type: this.name, attrs: { id, text } }).run();
        },
    };
  },

  addKeyboardShortcuts() {
    return { 'Mod-Alt-f': () => this.editor.commands.insertFootnote() };
  },
});
