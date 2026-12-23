---
name: interactive-media
description: Select and use media engines deliberately - 3D, canvas, Lottie, SVG timelines and asset pipelines - one engine per layer, with measured cost and a fallback. Load before adding a media library or effect.
metadata:
  opencode/autoinvoke: false
---

# Interactive Media

Original V22 skill. Choose the engine after the job is defined, not the other way round.

## When to load
Before adding a 3D scene, canvas, Lottie player, SVG timeline or any media library - and when reviewing an existing one.

## Procedure
1. Inspect existing dependencies and engines first; most jobs are already covered.
2. Define the job in one sentence (for example "explain the pipeline with a six-second vector loop").
3. Choose the lightest engine that does that job.
4. One engine per layer - never two animation engines doing the same job.
5. Measure bundle and runtime cost.
6. Provide a fallback for weak devices and reduced motion.

## Engine map
| Engine | Use it for | Not for |
| --- | --- | --- |
| motiondivision/motion | React/JS UI states, layout, gestures, scroll (the default UI layer) | heavy 3D |
| juliangarnier/anime | SVG line drawing, timeline sequencing, non-React pages | CSS micro-transitions |
| airbnb/lottie-web | playing designer-made vector graphics | UI state transitions |
| konvajs/konva | canvas editors, diagrams, games | page layout |
| lume/lume | 3D interfaces where 3D is the concept | ordinary marketing pages |
| motion-canvas/motion-canvas | brand films and explainers exported as video | runtime site animation |
| blender/blender | offline asset creation exported as GLB | runtime rendering |

## Reference sources (inspect, do not adopt as an engine)
- flohoeller/affectui: component inspiration only - verify license before copying; it is not a media engine to install.

## Rules by medium
- **3D:** a scene budget (draw calls, polygons, texture sizes), GLB with Draco compression, mobile GPU tiers, a poster fallback and a reduced-motion path.
- **Canvas:** handle device pixel ratio, resize, cleanup and hit testing, and give anything it conveys an accessible alternative.
- **Lottie:** choose the player deliberately, watch asset size, expose playback control and respect reduced motion.
- **Asset pipeline:** Blender to GLB, After Effects to Lottie, motion-canvas to MP4; never ship source project files.
- **Licensing and provenance:** verify before adoption and record the source, license and date.

## Verification
Bundle size, FPS, memory, and fallback screens at mobile sizes are measured and reported.
