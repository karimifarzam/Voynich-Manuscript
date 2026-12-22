import '@fontsource-variable/instrument-sans/wght.css';
import '@fontsource-variable/instrument-sans/wght-italic.css';
import '@fontsource-variable/newsreader/opsz.css';
import '@fontsource-variable/newsreader/opsz-italic.css';
import '@fontsource-variable/jetbrains-mono/wght.css';
import './styles/tokens.css';
import './styles/shell.css';
import './styles/editor.css';
import './styles/panes.css';
import { createRoot } from 'react-dom/client';
import { App } from './shell/App';
import { boot } from './shell/desk';

createRoot(document.getElementById('root') as HTMLElement).render(<App />);
void boot();
