# V0.6 — Research brief: original-media viewer and educational 3D fidelity

Parent commit: 5cbadee42f5e6b6d1362a67764d02efbf2c8052f. V0.2–V0.5 remain unchanged.

## User outcome and scope
A set of still photographs or a full-turn video may be displayed locally as original two-dimensional media. A sequence of photographs is not a three-dimensional model, and video playback is not free-angle rendering. V0.6 implements a local viewer, not reconstruction. No operational weapon reconstruction, weapon-specific capture guidance, mechanism simulation, hidden geometry inference or geometry generation. No user-supplied media committed.

## Research findings for museum and non-weapon educational objects
- Smithsonian Museum Conservation Institute, https://mci.si.edu/3d-technologies : image-based 3D technologies can derive spatial data from photographs. Suitability depends on the object and available visual evidence.
- European Commission, https://digital-strategy.ec.europa.eu/en/library/basic-principles-and-tips-3d-digitisation-cultural-heritage : method selection depends on object characteristics, intended use, and resources; glossy or transparent surfaces pose limitations.
- Minneapolis Institute of Art, https://new.artsmia.org/art-artists/research/case-studies/3d-modeling-of-mia-collections : museums distinguish visual presentation from geometric measurement; reflectivity and transparency can affect results.
- Previous viewer references: https://github.com/Smithsonian/dpo-voyager and https://github.com/KhronosGroup/glTF-Sample-Viewer . No third-party reconstruction code is integrated or linked as a workflow.

## Acceptance distinctions
1. Original media: preserve photos/videos as supplied; no claims about complete angle coverage. V0.6 is this category.
2. Illustrative non-weapon 3D: synthetic visuals are labelled illustrative and not dimensionally certified.
3. Independently reviewed non-weapon model: requires source rights, provenance, asset validation, visual evidence and an independent review. V0.5 assets have partial structural checks only, not official validation.
4. Unobservable details remain unverified. A 360-degree view is not a guarantee of complete geometry.

## Prototype
Offline single-file photo sequence and video playback. Uses local blob URLs, no file upload, no persistent storage, no external dependencies. User controls photo order by selecting files as presented by the browser; the app does not infer angles or extract frames. File-count, metadata/type and size limits are prototype defaults, not capture requirements. MIME and extension checks are not content verification; actual decoding by browser still required. Video codec support varies.

## Acceptance and remaining work
- Policy checks cover allowed media, limits, mixed selection rejection and sequence navigation.
- Static CSP checks and labels distinguish media from geometry.
- Actual browser decoding, local-file URL compatibility, object URL lifecycle and accessibility require browser tests.
- No reconstruction performed; no new 3D asset generated, no installer, no merge into main.
