# ARMY 3D MODEL CREATOR V0.10 — Fixed educational model player

Parent: 0d96cb3d73a29929931d929625f5b3ccbfbc5e28. A self-contained HTML player for two fixed non-weapon educational fixtures: Box and BoxVertexColors. The vertex positions and triangle indices were read from the actual committed GLBs. The Box root transform is applied; BoxVertexColors is centered. Color and shading are simplified; this is not a complete glTF renderer. No arbitrary model import, reconstruction, internal mechanisms, or assembly simulation. Four other GLB assets remain unintegrated.

The file is intended for standalone offline presentations. It provides angle presets, two rotation sliders, zoom, notes toggle, and a fullscreen request. All content is embedded; no remote resources. WebGL was unavailable in local Chromium, so the Canvas fallback was added. In the final Chromium offline-context test, 14/14 checks passed using inline HTML; direct file URL was blocked by environment policy. Fullscreen and the WebGL path were not verified. The HTML blob SHA matches the exact locally tested file.

## Research decisions and next gates
- Keep fixed-source provenance, distinguish simplified rendering from measured accuracy. Reuse [Khronos format validator](https://github.com/KhronosGroup/glTF-Validator) as a future independent format check; not yet run.
- [Smithsonian Voyager](https://github.com/Smithsonian/dpo-voyager) and [Khronos Sample Viewer](https://github.com/KhronosGroup/glTF-Sample-Viewer) remain references for educational presentation and material rendering; no code integrated.
- Next: independent tests on Windows/macOS, direct-file launch, fullscreen, WebGL availability, and display fidelity for curated non-weapon samples. No reconstruction of weapon-related media or simulation of weapon parts. Keep original recognition media separate in V0.6.
- V0.7 authoring and V0.8 catalog are not integrated into V0.10. No native installer, full glTF parser, PBR lighting, or photo/video-to-3D capability. All previous versions preserved.
