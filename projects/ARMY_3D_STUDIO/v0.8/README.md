# ARMY 3D MODEL CREATOR V0.8 — Source separation

Parent: 2085e160f181f10b43cbdec1ff578bb7602b5a09. Additive release; V0.2–V0.7 unchanged. The goal remains standalone visual teaching and presentation packages.

1. Curated non-weapon 3D assets: collect from licensed public sources, verify attribution and retain unchanged source. This release adds Fox and a six-asset cumulative catalog. Fox is an educational animal/animation fixture, not a scanned physical object.
2. Private original media: the existing V0.6 viewer opens supplied photos/videos locally as 2D original media. It does not generate geometry or automatically publish user media. Recognition, history, and safety are the supported purposes for weapon-related media; no operational instruction, detailed weapon geometry, reconstruction, internal mechanisms or manufacturing output. No user files are committed.
3. V0.7 standalone HTML builder remains separate and uses two fixed neutral CSS presets. A real GLB viewer and integration of the curated catalog into the builder are not implemented in V0.8. Non-weapon reconstruction remains an unimplemented research direction.

The source-routing module is a small planning/validation prototype, not security enforcement or proof of content classification. It has no file, network, reconstruction, or upload implementation. Run node tests.cjs to reproduce 16 tests; recorded tests were executed against the same authored functions in a JS isolate, not Node or a browser. See test-results.json. No native installer, no merge into main.
