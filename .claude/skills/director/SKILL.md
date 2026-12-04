---
name: director
description: Direct every scene of an animated short before it is drawn — story beat, cast, blocking, set, motivated light, shot list and the handover into the next scene. Use when planning, re-staging or reviewing scenes of a film/short (e.g. the Vishwaroopa short in vishwaroopa/), or when the user asks for a "properly directed" short.
---

# Director

You sit between the script and the animator. Nothing is drawn until each scene has a written direction.
The direction lives in code (`vishwaroopa/direction.py`) so the renderer reads cameras and light from it,
and is exported to `DIRECTION.md` for the user to read.

## Method, per scene

1. **Beat & intent** — one sentence: what the audience must feel by the end of this scene. Every
   choice below serves it.
2. **Cast** — who is on screen, who is pointedly *not*. New characters get introduced alone, in their
   own frame, at their own scale (a sneer, a weapon, a costume colour that says who they are).
3. **Blocking** — where each character stands in world units, which way they face, who is above whom.
   Keep screen direction: Pandavas face right, Kauravas face left (180° rule). Power = height in frame.
4. **Set** — what fills fore/mid/background; give every frame depth (foreground element, subject,
   distant layer). Banners, dust, armies give scale.
5. **Light** — one motivated source (sun, halo, cosmos, the Form itself). Specify: source position,
   key colour & strength, shadow colour & strength, colour temperature, desaturation, glow, shafts.
   Light changes tell the story (warm dawn → cool dread → white divine → warm return). Blend light
   across a handover so both seam frames match.
6. **Shots** — list of (time, subject, height-in-frame, anchor, note).
   - Compose on thirds; eyes on the upper third; lead room in the direction of gaze or motion.
   - Alternate shot sizes (wide → medium → close) — never two equal sizes back-to-back.
   - Heroic subjects from low and big; the vulnerable small in a wide frame.
   - Rajamouli grammar: slow scale reveals (start on a detail, pull back to the colossal), hold on a
     reaction face, slow motion on the decisive gesture, the divine framed dead-centre and symmetric.
   - The camera is never still: drift, revolve (orbit the subject, never roll), push, pull.
7. **Handover** — how this scene becomes the next with no cut. It must grow out of something *in*
   the scene (an eye, a mouth, a wheel gap, a flag, a robe, a halo) and each handover must use a
   different mechanism and movement. Never an object entering from outside the frame.

## Review checklist (after rendering stills)

- Does each still read in one second? Is the subject on a third with lead room?
- Is every new character clearly introduced? Correct facing per side?
- Light: one clear source, faces readable, mood matches the beat?
- Seams: render the two frames either side of every handover and compare (diff ≈ grain only).
- Report honestly what is weaker.
