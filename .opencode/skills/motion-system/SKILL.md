---
name: motion-system
description: Design purposeful motion as a system per brand - layers, tokens, choreography, scroll storytelling, microinteractions, performance budget, reduced motion and verification. Load for any motion beyond a trivial hover.
metadata:
  opencode/autoinvoke: false
---

# Motion System

Original V22 skill. Motion is a language with grammar, not a pile of effects: define it once, then compose from it.

## When to load
Any motion beyond a trivial hover: page transitions, entrances, scroll effects, state changes, microinteractions and media.

## Layer model
- **Feedback** - the interface answers (press, hover, focus, drag, error).
- **Transition** - one state becomes another (open/close, route change).
- **Narrative** - motion tells the page's story (scroll, reveal, sequence).
- **Ambient** - slow, optional life (background drift, idle states).
- **Media** - motion that is the content (video, Lottie, 3D).

Each layer has one job; never use a narrative effect where feedback is needed.

## Tokens
- Durations: fast 120-180ms (feedback), base 200-300ms (transition), scene 400-800ms (narrative).
- Easing families: standard, enter (decelerate), exit (accelerate) - named, not ad hoc cubic-bezier values.
- Springs: stiffness, damping and mass for physical, interruptible motion.
- Stagger: 20-60ms between siblings.
- Distance and scale: small moves for feedback, larger for scenes; define the steps.

## Choreography
- Entrance order follows the reading path.
- One focal motion at a time; everything else supports it.
- Exits are faster than entrances.
- Interruption is designed: when state changes mid-animation, the newer state wins cleanly.

## Scroll storytelling
Pin, reveal and progress mapping only when they serve the narrative; never trap the scroll; always provide a static equivalent that carries the same meaning.

## Microinteractions
Press, hover, focus and drag feedback - consistent across components and quiet by default.

## Performance budget
Animate transform and opacity only; no layout thrash; measure frame cost rather than assuming it.

## Reduced motion
Replace movement with opacity or instant state changes, preserve the meaning and never simply delete feedback. Every effect has a reduced-motion equivalent.

## Verification
Interaction captures for the key states, a reduced-motion pass, and mobile frame cost measured.
