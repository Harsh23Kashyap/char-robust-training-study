# website

Static site for this study, built with Vite and TypeScript.

- `npm ci`, then `npm run build` (writes `dist/` from validated results through `build/project_data.py`).
- `npm run check` compares every field of `public/data.json` back to the results.
- `npm run preview` serves `dist/` on 127.0.0.1.
- Base path: `SITE_BASE` (default `./`).
- `tools/check_export.py <file>` checks an exported file's provenance.
