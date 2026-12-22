import type { Editor } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { Target } from 'lucide-react';
import { useState } from 'react';
import { countWords, formatCount, readingMinutes } from '../domain/stats';
import { changeSettings } from '../shell/desk';
import { useApp } from '../shell/store';
import { Popover } from '../shell/ui';
import { plainText } from './markdown';

function GoalEditor({ goal, close }: { goal: number; close(): void }) {
  const [value, setValue] = useState(goal ? String(goal) : '');
  return (
    <form
      className="goal-form"
      onSubmit={(event) => {
        event.preventDefault();
        changeSettings({ wordGoal: Math.max(0, Math.round(Number(value) || 0)) });
        close();
      }}
    >
      <label htmlFor="word-goal">Word goal</label>
      <div className="goal-row">
        <input id="word-goal" type="number" min={0} step={50} placeholder="e.g. 2000" value={value} onChange={(event) => setValue(event.target.value)} autoFocus />
        <button type="submit" className="button is-primary">
          Set
        </button>
      </div>
      {goal > 0 && (
        <button type="button" className="button is-quiet" onClick={() => { changeSettings({ wordGoal: 0 }); close(); }}>
          Remove goal
        </button>
      )}
    </form>
  );
}

/** The line under the page: how much is written, and how far along a word goal. */
export function StatusBar({ editor }: { editor: Editor }) {
  const goal = useApp((state) => state.settings.wordGoal);
  const stats = useEditorState({
    editor,
    selector: ({ editor: e }) => {
      const { from, to, empty } = e.state.selection;
      const text = plainText(e.state.doc);
      return {
        words: countWords(text),
        characters: text.replace(/\n/g, '').length,
        selected: empty ? 0 : countWords(e.state.doc.textBetween(from, to, ' ')),
      };
    },
    equalityFn: (a, b) => b !== null && a.words === b.words && a.characters === b.characters && a.selected === b.selected,
  });
  const progress = goal ? Math.min(1, stats.words / goal) : 0;

  return (
    <footer className="status-bar">
      <span className="status-words">
        {stats.selected ? `${formatCount(stats.selected)} of ${formatCount(stats.words)} words selected` : `${formatCount(stats.words)} ${stats.words === 1 ? 'word' : 'words'}`}
      </span>
      <span>{formatCount(stats.characters)} characters</span>
      {stats.words > 0 && <span>{readingMinutes(stats.words)} min read</span>}
      <span className="status-space" />
      <Popover
        placement="top-end"
        className="menu menu-pad"
        trigger={({ toggle, ref }) => (
          <button ref={ref} type="button" className="status-goal" onClick={toggle} title="Set a word goal">
            <Target size={13} />
            {goal ? (
              <>
                <span className="goal-track" aria-hidden="true">
                  <span className="goal-fill" style={{ width: `${progress * 100}%` }} />
                </span>
                <span>
                  {Math.round(progress * 100)}% of {formatCount(goal)}
                </span>
              </>
            ) : (
              <span>Set goal</span>
            )}
          </button>
        )}
      >
        {(close) => <GoalEditor goal={goal} close={close} />}
      </Popover>
    </footer>
  );
}
