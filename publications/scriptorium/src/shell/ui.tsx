import { autoUpdate, computePosition, flip, offset, type Placement, shift } from '@floating-ui/dom';
import { X } from 'lucide-react';
import {
  type ButtonHTMLAttributes,
  type ReactNode,
  type Ref,
  type RefObject,
  useEffect,
  useId,
  useLayoutEffect,
  useRef,
  useState,
} from 'react';
import { createPortal } from 'react-dom';

/** A square button that shows only an icon. `label` is what it does, for the tooltip and screen readers. */
export function IconButton({
  label,
  active,
  children,
  className = '',
  ref,
  ...rest
}: { label: string; active?: boolean; ref?: Ref<HTMLButtonElement> } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      ref={ref}
      type="button"
      className={`icon-button ${active ? 'is-active' : ''} ${className}`}
      title={label}
      aria-label={label}
      aria-pressed={active === undefined ? undefined : active}
      // Toolbar buttons must not take focus from the text being formatted.
      onMouseDown={(event) => event.preventDefault()}
      {...rest}
    >
      {children}
    </button>
  );
}

/** Keep `floating` placed beside `anchor` while both are on screen. */
export function useFloating(
  anchor: RefObject<Element | null> | { getBoundingClientRect(): DOMRect } | null,
  floating: RefObject<HTMLElement | null>,
  open: boolean,
  placement: Placement = 'bottom-start',
) {
  useLayoutEffect(() => {
    const reference = anchor && 'current' in anchor ? anchor.current : anchor;
    const element = floating.current;
    if (!open || !reference || !element) return;
    const update = () =>
      computePosition(reference, element, {
        placement,
        strategy: 'fixed',
        middleware: [offset(6), flip({ padding: 8 }), shift({ padding: 8 })],
      }).then(({ x, y }) => {
        element.style.left = `${Math.round(x)}px`;
        element.style.top = `${Math.round(y)}px`;
        element.style.visibility = 'visible';
      });
    if (reference instanceof Element) return autoUpdate(reference, element, update);
    void update();
  }, [anchor, floating, open, placement]);
}

/** A button that opens a small menu or panel beside itself. Closes on Escape or a click elsewhere. */
export function Popover({
  trigger,
  children,
  placement = 'bottom-start',
  className = 'menu',
}: {
  trigger: (props: { open: boolean; toggle(): void; ref: RefObject<HTMLButtonElement | null> }) => ReactNode;
  children: (close: () => void) => ReactNode;
  placement?: Placement;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const anchor = useRef<HTMLButtonElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  useFloating(anchor, panel, open, placement);

  useEffect(() => {
    if (!open) return;
    const onDown = (event: PointerEvent) => {
      const target = event.target as Node;
      if (!panel.current?.contains(target) && !anchor.current?.contains(target)) setOpen(false);
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false);
        anchor.current?.focus();
      }
    };
    document.addEventListener('pointerdown', onDown, true);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', onDown, true);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  return (
    <>
      {trigger({ open, toggle: () => setOpen((value) => !value), ref: anchor })}
      {open &&
        createPortal(
          <div ref={panel} className={`floating ${className}`} style={{ visibility: 'hidden' }}>
            {children(() => setOpen(false))}
          </div>,
          document.body,
        )}
    </>
  );
}

/** One row of a menu. */
export function MenuItem({
  icon,
  children,
  hint,
  checked,
  danger,
  ...rest
}: { icon?: ReactNode; hint?: string; checked?: boolean; danger?: boolean } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" className={`menu-item ${danger ? 'is-danger' : ''}`} role="menuitem" aria-checked={checked} {...rest}>
      {icon !== undefined && <span className="menu-icon">{icon}</span>}
      <span className="menu-text">{children}</span>
      {hint && <kbd className="menu-hint">{hint}</kbd>}
      {checked && <span className="menu-check">✓</span>}
    </button>
  );
}

/** A window over the page for a task with its own steps. Closes on Escape or a click outside. */
export function Dialog({ title, onClose, children, wide }: { title: string; onClose(): void; children: ReactNode; wide?: boolean }) {
  const titleId = useId();
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKey);
    box.current?.focus();
    return () => document.removeEventListener('keydown', onKey);
  }, [onClose]);

  return createPortal(
    <div className="dialog-backdrop" onPointerDown={(event) => event.target === event.currentTarget && onClose()}>
      <div className={`dialog ${wide ? 'is-wide' : ''}`} role="dialog" aria-modal="true" aria-labelledby={titleId} ref={box} tabIndex={-1}>
        <header className="dialog-head">
          <h2 id={titleId}>{title}</h2>
          <IconButton label="Close" onClick={onClose}>
            <X size={16} />
          </IconButton>
        </header>
        <div className="dialog-body">{children}</div>
      </div>
    </div>,
    document.body,
  );
}

/** The platform key for shortcuts: ⌘ on Apple devices, Ctrl elsewhere. */
export const MOD = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘' : 'Ctrl';
