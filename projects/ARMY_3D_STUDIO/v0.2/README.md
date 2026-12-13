# ARMY 3D STUDIO — V0.2 offline learning

Standalone public-source prototype. Open index.html directly in a modern browser; no network, installation or external assets. Use the built-in learning catalog, quiz and local progress backup. V0.1 remains separate and is not copied to this repository.

## Scope
- Six self-authored demo lessons, two abstract exterior box/case illustrations, six quiz questions; all content is labelled illustrative, not officially approved.
- Vietnamese diacritic-insensitive search, category filter, canvas rotation/zoom, accessible form controls.
- Versioned localStorage records, bounded JSON backup/restore, explicit confirmation before replacing/resetting progress; no personal identifiers.
- No operational weapons instruction, weapon geometry, mechanical internals or firing simulation. User-provided imagery/video and internal data are not published.

## Verification
Run `node tests.cjs` to reproduce 26 logic cases. The committed tests were executed directly against the same core factory in a JavaScript isolate; 5 static build checks were also performed. See test-results.json. Browser/file-URL storage behavior and macOS/Windows binaries are not yet verified. This version uses a canvas projection, not Three.js, GLB or SQLite. No production release is claimed.

## Architecture
index.html embeds core.js and the UI; core.js is mirrored separately for testing. Any change must update both copies. No dependencies. Further work: single-source packaging, integration/browser tests, approved lesson workflow, local database, neutral-model asset pipeline.

Research references (not incorporated): https://github.com/mrdoob/three.js ; https://github.com/google/model-viewer ; https://github.com/KhronosGroup/glTF .
