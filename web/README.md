# Browser UI

`index.html` is a single-page courtroom UI that runs a deliberation against OpenRouter. Open it in a browser; it
needs no build step.

It has two routing modes, chosen in the "Model routing" dropdown:

- **Direct** (the default): the page calls OpenRouter itself. Your API key is kept in the browser's
  `localStorage` and sent from the browser.
- **Via backend proxy**: the page calls [`backend/`](backend/README.md), a small Express server that holds the key
  on the server and keeps a per-session log in memory.

The Posit site publishes a copy of this folder (without `backend/`) as its live courtroom app
(`scripts/build_posit_site_pages.py`).
