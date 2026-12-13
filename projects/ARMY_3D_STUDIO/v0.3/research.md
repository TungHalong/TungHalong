# V0.3 — Technical research and acceptance gates

Parent version: 6550cdc779aebd470c8844c637ad75be6bf51764. V0.2 remains intact. This release adds a separate, dependency-free simulated review board for its six existing non-weapon lessons.

## Research sources (README reviewed except Playwright, repository metadata only)
- [Khronos glTF-Validator](https://github.com/KhronosGroup/glTF-Validator/blob/main/README.md): glTF 2.0 format/asset validation and JSON reports; Apache-2.0 repository metadata. Format conformance does not verify real-world accuracy.
- [Khronos glTF-Sample-Assets](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/README.md): examples for renderer conformance; check individual model README and credits before use. No assets copied.
- [glTF Transform](https://github.com/donmccurdy/glTF-Transform/blob/main/README.md): general SDK for glTF 2.0; MIT repository metadata. Research only, no integration.
- [sql.js](https://github.com/sql-js/sql.js/blob/master/README.md): SQLite WebAssembly in-memory database; changes require explicit persistence. README states MIT for sql.js and public domain for SQLite; repository metadata did not resolve a license identifier. Verify selected release before distribution.
- [Ajv](https://github.com/ajv-validator/ajv/blob/master/README.md): JSON Schema validation; MIT repository metadata. Research only.
- [Playwright](https://github.com/microsoft/playwright): repository metadata identifies browser testing across Chromium, Firefox and WebKit; README fetch failed; no runtime testing in this round.
- Prior references: https://github.com/mrdoob/three.js ; https://github.com/google/model-viewer ; https://github.com/KhronosGroup/glTF .

## Data quality and safety
Separate source identity, rights, content accuracy and safety. A passing file-format check is not provenance, authorization or real-world accuracy. Review steps in this prototype are simulation only, restricted to six fixed non-weapon lessons. No actual approval, reviewer identity, weapon mechanics or internal material. The public branch contains no user-uploaded images or video.

## Next acceptance gates
1. Single-source deterministic packaging and exact committed artifact verification.
2. Run existing and new logic suites under Node; browser tests covering offline navigation, keyboard access, storage denial and viewport layouts.
3. Establish real reviewer authorization and verified source/license evidence outside the simulation before any official publication. Maintain versioned audit data; a client-side journal is not tamper-proof.
4. Evaluate neutral educational sample rendering independently from content validation. No operational weapon simulation.
5. Compare browser storage with local SQLite and transactional backup/restore; verify interrupted writes, reopen and restore before claiming persistence.
6. Package Windows/macOS only after runtime tests, dependency/license inventory and reproducible build evidence. No native build yet.

## Known limitations
LocalStorage is best effort; this version exports the audit JSON but has no UI import or official approval workflow. No access control, signatures or tamper-proof audit, no Three.js, GLB, SQLite, AI or native binary. V0.2 learner progress is separate. Static HTML generation and logic tests are not a browser test.
