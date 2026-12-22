import type { Editor } from '@tiptap/core';
import { NodeSelection } from '@tiptap/pm/state';
import { Copy, GripVertical, Heading1, Heading2, Heading3, List, ListOrdered, ListTodo, Pilcrow, Plus, Sparkles, TextQuote, Trash2 } from 'lucide-react';
import { type RefObject, useEffect, useRef, useState } from 'react';
import { attachQuote } from '../assistant/session';
import { MenuItem, Popover } from '../shell/ui';

interface Target {
  /** Document position just before the block. */
  pos: number;
  top: number;
}

const LISTS = new Set(['bulletList', 'orderedList', 'taskList']);

/** The block under a vertical screen position: a top-level block, or one item of a list. */
function blockAt(editor: Editor, clientY: number): { pos: number; dom: HTMLElement } | null {
  const { view } = editor;
  const box = view.dom.getBoundingClientRect();
  if (clientY < box.top || clientY > box.bottom) return null;
  const found = view.posAtCoords({ left: box.left + Math.min(120, box.width / 2), top: clientY });
  if (!found) return null;
  const resolved = view.state.doc.resolve(found.pos);
  let pos: number;
  if (resolved.depth === 0) {
    // Between blocks, or on a block with no text in it such as a divider or picture.
    pos = found.inside >= 0 ? found.inside : resolved.nodeAfter ? found.pos : -1;
  } else {
    const top = resolved.node(1);
    pos = LISTS.has(top.type.name) && resolved.depth >= 2 ? resolved.before(2) : resolved.before(1);
  }
  if (pos < 0) return null;
  const dom = view.nodeDOM(pos);
  return dom instanceof HTMLElement ? { pos, dom } : null;
}

/**
 * The grip that appears beside the block under the pointer. Drag it to move the
 * block, click it for the block's menu, or use the plus to add a block below.
 */
export function BlockHandle({ editor, container }: { editor: Editor; container: RefObject<HTMLElement | null> }) {
  const [target, setTarget] = useState<Target | null>(null);
  const menuOpen = useRef(false);
  const dragging = useRef(false);

  useEffect(() => {
    const element = container.current;
    if (!element) return;
    const onMove = (event: MouseEvent) => {
      if (menuOpen.current || dragging.current || editor.isDestroyed) return;
      const block = blockAt(editor, event.clientY);
      if (!block) return setTarget(null);
      const frame = element.getBoundingClientRect();
      const top = block.dom.getBoundingClientRect().top - frame.top + element.scrollTop;
      setTarget((current) => (current && current.pos === block.pos && Math.abs(current.top - top) < 1 ? current : { pos: block.pos, top }));
    };
    const hide = () => {
      if (!menuOpen.current) setTarget(null);
    };
    element.addEventListener('mousemove', onMove);
    element.addEventListener('mouseleave', hide);
    element.addEventListener('keydown', hide);
    return () => {
      element.removeEventListener('mousemove', onMove);
      element.removeEventListener('mouseleave', hide);
      element.removeEventListener('keydown', hide);
    };
  }, [editor, container]);

  if (!target) return null;
  const node = editor.state.doc.nodeAt(target.pos);
  if (!node) return null;
  const end = target.pos + node.nodeSize;
  /** A cursor position inside the block, for commands that act on "the current block". */
  const inside = node.isTextblock ? target.pos + 1 : Math.min(target.pos + 2, end - 1);
  const chain = () => editor.chain().focus().setTextSelection(inside);

  const addBelow = () => {
    editor.chain().focus().insertContentAt(end, { type: node.type.name === 'listItem' || node.type.name === 'taskItem' ? node.type.name : 'paragraph', content: node.type.name === 'paragraph' || !node.type.name.endsWith('Item') ? undefined : [{ type: 'paragraph' }] }).run();
    const cursor = node.type.name.endsWith('Item') ? end + 2 : end + 1;
    editor.chain().focus().setTextSelection(cursor).insertContent('/').run();
    setTarget(null);
  };

  const startDrag = (event: React.DragEvent) => {
    const { view } = editor;
    const selection = NodeSelection.create(view.state.doc, target.pos);
    view.dispatch(view.state.tr.setSelection(selection));
    view.dragging = { slice: selection.content(), move: true };
    const dom = view.nodeDOM(target.pos);
    if (dom instanceof HTMLElement) event.dataTransfer.setDragImage(dom, 0, 0);
    event.dataTransfer.effectAllowed = 'move';
    event.dataTransfer.setData('text/plain', node.textContent);
    dragging.current = true;
  };

  return (
    <div className="block-handle" style={{ top: target.top }} contentEditable={false}>
      <button type="button" className="handle-button" title="Add a block below" aria-label="Add a block below" onMouseDown={(e) => e.preventDefault()} onClick={addBelow}>
        <Plus size={16} />
      </button>
      <Popover
        placement="bottom-start"
        trigger={({ toggle, ref, open }) => {
          menuOpen.current = open;
          return (
            <button
              ref={ref}
              type="button"
              className="handle-button handle-grip"
              title="Drag to move. Click for options."
              aria-label="Block options"
              draggable
              onDragStart={startDrag}
              onDragEnd={() => {
                dragging.current = false;
                setTarget(null);
              }}
              onClick={toggle}
            >
              <GripVertical size={16} />
            </button>
          );
        }}
      >
        {(close) => {
          const act = (run: () => unknown) => () => {
            run();
            close();
            setTarget(null);
          };
          return (
            <>
              <MenuItem icon={<Sparkles size={15} />} onClick={act(() => attachQuote('draft', node.textContent, { from: target.pos + 1, to: end - 1 }))} disabled={!node.textContent.trim()}>
                Ask Claude about this
              </MenuItem>
              <div className="menu-rule" />
              <div className="menu-label">Turn into</div>
              <MenuItem icon={<Pilcrow size={15} />} onClick={act(() => chain().clearNodes().run())}>Text</MenuItem>
              <MenuItem icon={<Heading1 size={15} />} onClick={act(() => chain().clearNodes().setHeading({ level: 1 }).run())}>Heading 1</MenuItem>
              <MenuItem icon={<Heading2 size={15} />} onClick={act(() => chain().clearNodes().setHeading({ level: 2 }).run())}>Heading 2</MenuItem>
              <MenuItem icon={<Heading3 size={15} />} onClick={act(() => chain().clearNodes().setHeading({ level: 3 }).run())}>Heading 3</MenuItem>
              <MenuItem icon={<List size={15} />} onClick={act(() => chain().clearNodes().toggleBulletList().run())}>Bulleted list</MenuItem>
              <MenuItem icon={<ListOrdered size={15} />} onClick={act(() => chain().clearNodes().toggleOrderedList().run())}>Numbered list</MenuItem>
              <MenuItem icon={<ListTodo size={15} />} onClick={act(() => chain().clearNodes().toggleTaskList().run())}>To-do list</MenuItem>
              <MenuItem icon={<TextQuote size={15} />} onClick={act(() => chain().clearNodes().setBlockquote().run())}>Quote</MenuItem>
              <div className="menu-rule" />
              <MenuItem icon={<Copy size={15} />} onClick={act(() => editor.chain().focus().insertContentAt(end, node.toJSON()).run())}>Duplicate</MenuItem>
              <MenuItem icon={<Trash2 size={15} />} danger onClick={act(() => editor.chain().focus().deleteRange({ from: target.pos, to: end }).run())}>Delete</MenuItem>
            </>
          );
        }}
      </Popover>
    </div>
  );
}
