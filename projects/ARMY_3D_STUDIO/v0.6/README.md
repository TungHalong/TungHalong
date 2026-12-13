# ARMY 3D STUDIO V0.6

Open index.html in a modern browser, choose a photo set or one video. It shows only original 2D media locally. No network, no persistence, no reconstruction, no automatic angle verification. The application does not produce GLB or any other 3D geometry. Browser/file/codec runtime remains untested.

Run `node tests.cjs` for 31 policy tests. 38/38 checks were executed against authored JavaScript in an isolate, including 7 static checks; no Node or browser execution claimed. See test-results.json and research.md. Existing V0.5 neutral GLB fixtures remain unchanged.
