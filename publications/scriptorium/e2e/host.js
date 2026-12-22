/*
 * A stand-in for the host a published page runs in, for tests. It offers the same
 * capabilities under `window.claude.use(name)`: a document store kept in
 * sessionStorage (so it survives a reload, like an account does), a signed-in user,
 * a download sink, and a Claude that answers from a script.
 */
(() => {
  const read = () => JSON.parse(sessionStorage.getItem('host:db') || '{}');
  const write = (store) => sessionStorage.setItem('host:db', JSON.stringify(store));
  const metadata = { fromCache: false, hasPendingWrites: false };
  const snapshot = (store, path) => ({
    id: path.split('/').pop(),
    exists: path in store,
    data: () => (path in store ? Object.freeze(structuredClone(store[path])) : undefined),
    metadata,
  });
  const parity = (path, even) => {
    if ((path.split('/').length % 2 === 0) !== even) throw new Error(`${path} names a ${even ? 'collection' : 'document'}`);
  };

  const db = {
    doc(path) {
      parity(path, true);
      return {
        get: async () => snapshot(read(), path),
        set: async (data) => {
          const text = JSON.stringify(data);
          if (text.length > 256 * 1024) throw new Error('document too large');
          const store = read();
          store[path] = JSON.parse(text);
          write(store);
        },
        delete: async () => {
          const store = read();
          delete store[path];
          write(store);
        },
      };
    },
    collection(path) {
      parity(path, false);
      return {
        get: async () => {
          const store = read();
          const docs = Object.keys(store)
            .filter((key) => key.startsWith(`${path}/`) && !key.slice(path.length + 1).includes('/'))
            .map((key) => snapshot(store, key));
          return { docs, metadata };
        },
      };
    },
  };

  window.__host = { saved: [], asked: [] };

  /** Answers a question about a passage with one edit and one comment, a few words at a time. */
  const sample = async (turns, options = {}) => {
    window.__host.asked.push(turns);
    const last = turns[turns.length - 1].content;
    const passage = /Improve this\./.test(last) ? 'The manuscript was probably written in the fifteenth century.' : '';
    const reply = passage
      ? `Here is a tighter version that names the evidence.\n\n<edit>\n<find>${passage}</find>\n<replace>Radiocarbon dating places the manuscript in the **early fifteenth century**.</replace>\n<why>Says how we know.</why>\n</edit>\n\n<comment>\n<quote>It has never been read.</quote>\n<note>Say who has tried.</note>\n</comment>`
      : 'Open with the puzzle, then give your claim in one sentence.\n\n<insert>\n<text>## Why it matters\n\nA closing paragraph goes here.</text>\n<why>An ending to aim at.</why>\n</insert>';
    let text = '';
    for (const word of reply.split(/(?<=\s)/)) {
      if (options.signal?.aborted) throw { code: 'cancelled', message: 'stopped', text };
      text += word;
      options.onText?.({ text, delta: word });
      await new Promise((done) => setTimeout(done, 4));
    }
    return { text, truncated: false };
  };

  const capabilities = {
    db,
    sample,
    user: { id: async () => 'tester' },
    downloads: {
      save: async ({ filename, data }) => {
        const blob = data instanceof Blob ? data : new Blob([data]);
        const bytes = new Uint8Array(await blob.arrayBuffer());
        const binary = filename.endsWith('.docx');
        let base64 = '';
        if (binary) {
          let raw = '';
          for (const byte of bytes) raw += String.fromCharCode(byte);
          base64 = btoa(raw);
        }
        window.__host.saved.push({ filename, size: bytes.length, head: String.fromCharCode(...bytes.slice(0, 2)), text: binary ? '' : new TextDecoder().decode(bytes), base64 });
      },
    },
  };

  window.claude = { use: async (name) => (sessionStorage.getItem('host:off') ? null : (capabilities[name] ?? null)) };
})();
