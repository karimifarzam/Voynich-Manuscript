# Scriptorium: a writing desk for the essay

Scriptorium is a web app for writing an essay by hand while [the hypothesis essay](../../research/hypothesis/essay.md) stays open beside the page as a reference. The page is a block editor in the manner of Notion, with the formatting tools of a word processor. Any passage, in the draft or in the reference, can be selected and put to Claude as a question.

It is built to run as a claude.ai artifact. There it uses the viewer's own Claude for questions, keeps pages in the viewer's account, and offers exports as downloads. Opened anywhere else it still works as an editor: pages are kept in the browser and the Claude pane says that Claude is not available.

## What it does

| Part | What is there |
|---|---|
| Page | Title, headings, lists, to-dos, quotes, tables, pictures, links, footnotes, dividers, text colour and highlight, alignment. Type `/` for the block menu, or use the toolbar, the menu on a selection, or Markdown shortcuts such as `## ` and `- `. Each block has a grip for moving it or turning it into another kind. |
| Reference | The essay with its pictures and numbered sources, read-only. A menu jumps between its sections and a source number opens its note. Other texts can be added as references by pasting them or loading a `.md` or `.txt` file. |
| Claude | A conversation beside the page. Claude is sent the draft, the open reference and any passage attached to the question. It answers, and may propose an edit, an addition or a comment. Each proposal is a card. The draft changes only when the writer applies one, and the change can be undone. |
| Pages | Several pages, an outline of the open page, duplicate, trash and restore. |
| Tools | Find and replace, word count with an optional goal, undo and redo, named versions that can be previewed and restored, focus mode, light and dark themes, three page fonts. |
| Export | Word (`.docx`), Markdown, a standalone web page and plain text. Footnotes, tables and pictures are carried into each format that can hold them. |

`Ctrl` or `⌘` with `/` lists the keyboard shortcuts.

## Where the writing is kept

Every change is written to the browser's storage within half a second. Under claude.ai it is then written to the viewer's account, in a private area that other viewers of the page cannot read, the owner included. A page opened on a second device is fetched from the account. If the same page was changed in two places, the newer copy opens and the other is kept in the version history.

The line at the foot of the page list says which of these applies: saved to the account, saved in this browser only, or not being saved.

## Run it

Node 22.12 or later.

```sh
cd publications/scriptorium
npm install
npm run dev
```

`npm run dev` and `npm run build` first run [the reference builder](scripts/build-reference.mjs). It reads the essay's Markdown, which stays the only source of the text, and writes the reference data to `src/generated/` and its pictures to `public/reference/`. Both are rebuilt each time and are not committed.

| Command | What it does |
|---|---|
| `npm run build` | Type-checks, then writes the page and its files to `dist/`. Publishing those files as an artifact gives the hosted app. |
| `npm test` | Unit tests for locating passages, reading Claude's proposals and the saving logic. |
| `npm run e2e` | Run it after `npm run build`. Drives the built app in Chromium through writing, formatting, asking Claude, applying proposals, exporting, reloading and a second device. It needs Playwright with Chromium installed, which is not among the dependencies. |

The end-to-end run uses [a stand-in for the claude.ai host](e2e/host.js), written from the platform's description of its interface. It answers Claude calls from a script and keeps account data in the tab. A pass shows that the app behaves correctly against that description. It is not a test against claude.ai itself.

Published as an artifact, the page declares these capabilities: `sample` (Claude), `db` and `user` (account storage), `downloads` (exports), `assets` (uploaded pictures) and `ui` (the app draws its own share controls).

## How the source is arranged

| Folder | What belongs there |
|---|---|
| [`src/platform`](src/platform/) | The one place that touches the host: finding its services, the two stores (browser and account), and [the repository](src/platform/repository.ts) that writes to both and reconciles them. |
| [`src/domain`](src/domain/) | Logic with no interface: document types, counts, finding a quoted passage in text, parsing Claude's proposals. |
| [`src/editor`](src/editor/) | The page: editor extensions, toolbar, block menu, selection menu, block grip, footnotes, find and replace, status bar. |
| [`src/reference`](src/reference/) | The reference pane and its Markdown reader. |
| [`src/assistant`](src/assistant/) | The Claude pane, [the instructions Claude is given](src/assistant/prompt.ts) and the conversation state. |
| [`src/export`](src/export/) | The four export formats. |
| [`src/shell`](src/shell/) | The frame around them: app state, layout rules for the side panes, top bar, page list and dialogs. |
| [`src/styles`](src/styles/) | Colour and type tokens, then one stylesheet each for the frame, the page and the side panes. |
