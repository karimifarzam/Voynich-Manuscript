import { marked, type Token, type Tokens } from 'marked';
import { Fragment, memo, type ReactNode, useMemo } from 'react';

interface Options {
  /** Called when a note marker such as [^7] is clicked. Without it, markers are plain text. */
  onNote?: (number: number) => void;
  /** Draw pictures. Only for text that ships with the app; other text shows the caption. */
  images?: boolean;
  /** Give headings ids, so a list of sections can jump to them. */
  headingIds?: boolean;
}

/** A heading's text as an id: "2. A reason to hide" becomes "s-2-a-reason-to-hide". */
export function headingId(text: string): string {
  return 's-' + text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function plain(tokens: Token[] | undefined): string {
  return (tokens ?? []).map((token) => ('tokens' in token && token.tokens ? plain(token.tokens) : 'text' in token ? String(token.text) : '')).join('');
}

/** Split running text on note markers, turning each marker into a button. */
function withNotes(text: string, options: Options, key: string): ReactNode {
  if (!options.onNote || !text.includes('[^')) return text;
  const onNote = options.onNote;
  return text.split(/(\[\^\d+\])/).map((piece, index) => {
    const match = piece.match(/^\[\^(\d+)\]$/);
    if (!match) return <Fragment key={`${key}-${index}`}>{piece}</Fragment>;
    const number = Number(match[1]);
    return (
      <button key={`${key}-${index}`} type="button" className="note-ref" title={`Show note ${number}`} onClick={() => onNote(number)}>
        {number}
      </button>
    );
  });
}

function inline(tokens: Token[] | undefined, options: Options, prefix: string): ReactNode {
  return (tokens ?? []).map((token, index) => {
    const key = `${prefix}.${index}`;
    switch (token.type) {
      case 'strong':
        return <strong key={key}>{inline(token.tokens, options, key)}</strong>;
      case 'em':
        return <em key={key}>{inline(token.tokens, options, key)}</em>;
      case 'del':
        return <del key={key}>{inline(token.tokens, options, key)}</del>;
      case 'codespan':
        return <code key={key}>{token.text}</code>;
      case 'br':
        return <br key={key} />;
      case 'link': {
        const children = inline(token.tokens, options, key);
        // Only secure web addresses become links; anything else stays as its text.
        if (!/^https:\/\//i.test(token.href)) return <Fragment key={key}>{children}</Fragment>;
        return (
          <a key={key} href={token.href} target="_blank" rel="noopener noreferrer">
            {children}
          </a>
        );
      }
      case 'image':
        return <Fragment key={key}>{token.text ? `[${token.text}]` : ''}</Fragment>;
      case 'text':
        return 'tokens' in token && token.tokens ? (
          <Fragment key={key}>{inline(token.tokens, options, key)}</Fragment>
        ) : (
          <Fragment key={key}>{withNotes(token.text, options, key)}</Fragment>
        );
      case 'escape':
        return <Fragment key={key}>{token.text}</Fragment>;
      default:
        return <Fragment key={key}>{'raw' in token ? token.raw : ''}</Fragment>;
    }
  });
}

/** A paragraph that holds only a picture becomes a figure with its caption. */
function figure(token: Tokens.Paragraph, options: Options, key: string): ReactNode | null {
  const only = token.tokens?.length === 1 ? token.tokens[0] : null;
  if (!options.images || only?.type !== 'image' || !/^reference\/[\w.-]+$/.test(only.href)) return null;
  return (
    <figure key={key}>
      <img src={only.href} alt={only.text} loading="lazy" />
      {only.text && <figcaption>{only.text}</figcaption>}
    </figure>
  );
}

function blocks(tokens: Token[], options: Options, prefix: string): ReactNode {
  return tokens.map((token, index) => {
    const key = `${prefix}.${index}`;
    switch (token.type) {
      case 'heading': {
        const Tag = `h${Math.min(token.depth, 4)}` as 'h1' | 'h2' | 'h3' | 'h4';
        const id = options.headingIds ? headingId(plain(token.tokens)) : undefined;
        return (
          <Tag key={key} id={id}>
            {inline(token.tokens, options, key)}
          </Tag>
        );
      }
      case 'paragraph':
        return figure(token as Tokens.Paragraph, options, key) ?? <p key={key}>{inline(token.tokens, options, key)}</p>;
      case 'text':
        return <Fragment key={key}>{'tokens' in token && token.tokens ? inline(token.tokens, options, key) : token.text}</Fragment>;
      case 'blockquote':
        return <blockquote key={key}>{blocks(token.tokens ?? [], options, key)}</blockquote>;
      case 'list': {
        const list = token as Tokens.List;
        const items = list.items.map((item, itemIndex) => (
          <li key={`${key}.${itemIndex}`} className={item.task ? 'task' : undefined}>
            {item.task && <input type="checkbox" checked={Boolean(item.checked)} readOnly disabled />}
            {blocks(item.tokens, options, `${key}.${itemIndex}`)}
          </li>
        ));
        return list.ordered ? (
          <ol key={key} start={Number(list.start) || 1}>
            {items}
          </ol>
        ) : (
          <ul key={key}>{items}</ul>
        );
      }
      case 'code':
        return (
          <pre key={key}>
            <code>{token.text}</code>
          </pre>
        );
      case 'hr':
        return <hr key={key} />;
      case 'table': {
        const table = token as Tokens.Table;
        return (
          <div key={key} className="table-scroll">
            <table>
              <thead>
                <tr>
                  {table.header.map((cell, cellIndex) => (
                    <th key={cellIndex}>{inline(cell.tokens, options, `${key}.h${cellIndex}`)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {table.rows.map((row, rowIndex) => (
                  <tr key={rowIndex}>
                    {row.map((cell, cellIndex) => (
                      <td key={cellIndex}>{inline(cell.tokens, options, `${key}.${rowIndex}.${cellIndex}`)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        );
      }
      case 'space':
        return null;
      default:
        // Raw HTML and anything unrecognized is shown as the characters it is.
        return <p key={key}>{'raw' in token ? token.raw : ''}</p>;
    }
  });
}

/**
 * Markdown drawn as React elements. Nothing is ever inserted as HTML, so text from
 * Claude or from a pasted reference cannot carry markup into the page.
 */
export const Markdown = memo(function Markdown({ text, ...options }: { text: string } & Options) {
  const tokens = useMemo(() => marked.lexer(text), [text]);
  return <>{blocks(tokens, options, 'm')}</>;
});
