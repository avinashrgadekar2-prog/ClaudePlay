"""The director's breakdown for VISHWAROOPA (written before any animation; the film reads it).

Every scene has: intent (what the audience must feel), cast and blocking (who is where, facing where), set,
light (a motivated key light, its shadow, colour temperature, haze, glow, shafts), the shot list (each shot is
framed on a subject with a frame height and the screen point the subject sits on, so composition follows the
rule of thirds, eyelines get lead room, and heroes are framed low), and the handover to the next scene.

Run `python direction.py` to write DIRECTION.md, the readable version for the crew.
"""

# a shot: (time, subject point in the scene's own coords, frame height in those units, anchor (x, y) on screen
# as fractions of the frame, note).  Anchor (0.5, 0.5) centres the subject; (0.38, 0.36) puts it on the
# upper-left third crossing.

SCENES = {
    "A": dict(
        title="Kurukshetra",
        time=(0.0, 7.4),
        intent="Scale and dread. Two oceans of men, one small chariot between them. The conch is the first sound "
               "of war, and it comes from Krishna.",
        cast="Pandava army (left), Kaurava army (right), Bhishma and Drona tiny at the Kaurava front. Krishna at "
             "the reins of Arjuna's chariot in no-man's land, Arjuna behind him with Gandiva.",
        blocking="The chariot sits on the centre line between the armies, facing the Kauravas (screen right). "
                 "Krishna lifts Panchajanya to his lips, blows, lowers it, and cracks the reins. The chariot rolls "
                 "right and leaves a wall of dust.",
        set="Open plain, far hills, two front lines with banners and elephants, vultures circling, morning sun.",
        light=dict(src=(0.85, -0.05), key="#ffe6b0", key_amt=0.20, shadow="#4a4a8a", shadow_amt=0.22,
                   temp=(1.05, 1.0, 0.93), desat=0.0, glow=0.08, shafts=0.10),
        light_note="Low morning sun from screen right: warm on the Kaurava side, cool violet shadow behind the "
                   "Pandavas; soft shafts through the dust.",
        shots=[
            (0.0, (1700, -1700), 3100, (0.5, 0.5), "Extreme wide: the sun over Kurukshetra."),
            (2.2, (1350, 250), 4570, (0.5, 0.52), "Crane down: two armies, symmetrical, the chariot small at centre."),
            (3.3, (870, 520), 1150, (0.40, 0.38), "Medium on Krishna (left third, lead room right) as he raises "
                                                  "Panchajanya."),
            (4.4, (874, 520), 1090, (0.40, 0.38), "Hold through the blast: the rings travel out over both armies."),
            (5.5, (1000, 720), 2200, (0.45, 0.55), "Wide side: the chariot rolls out."),
            (6.0, (1180, 760), 2130, (0.5, 0.5), "Follow it."),
            (7.4, (940, 930), 1536, (0.5, 0.5), "Into the wall of dust it leaves behind."),
        ],
        handover="Dust: the camera drives into the dust cloud; B opens as we burst out of it alongside the chariot.",
    ),
    "B": dict(
        title="The ride",
        time=(7.4, 12.8),
        intent="Speed and pride: Arjuna as the hero he believes he is, until he sees who he must fight.",
        cast="Krishna (front, at the reins, facing right), Arjuna (behind, standing tall with Gandiva), the white "
             "team at full gallop.",
        blocking="Camera rides alongside at wheel height, cranes up to Krishna, then to Arjuna framed low and "
                 "heroic. The chariot reins in between the armies; Arjuna turns his head to look across.",
        set="Ground rushing past, far hills and the enemy line sliding by, dust kicking from the wheel.",
        light=dict(src=(0.5, -0.4), key="#fff0c8", key_amt=0.14, shadow="#3e4a8c", shadow_amt=0.18,
                   temp=(1.03, 1.0, 0.96), desat=0.0, glow=0.05, shafts=0.0),
        light_note="High hard sun: short shadows, bright tops, cool underside. No haze: everything crisp at speed.",
        shots=[
            (7.4, (180, -430), 1536, (0.5, 0.5), "Out of the dust on the wheel and panel."),
            (8.4, (200, -520), 1420, (0.5, 0.5), "The team at full gallop."),
            (8.9, (200, -890), 1000, (0.38, 0.38), "Crane up: Krishna at the reins (left third, looking into the "
                                                    "frame)."),
            (9.7, (200, -890), 960, (0.38, 0.38), "Hold."),
            (10.6, (-55, -1000), 820, (0.42, 0.32), "Arjuna, low and heroic: head high in frame."),
            (11.2, (-50, -1000), 840, (0.42, 0.33), "He looks across."),
        ],
        handover="Through the spokes: the camera drops to the stopped wheel; the Kaurava front is seen between the "
                 "spokes and we push through one gap.",
    ),
    "C": dict(
        title="The other side",
        time=(12.8, 17.8),
        intent="Every face is someone he loves. Each is introduced on its own, then the whole army at once.",
        cast="Drona in his chariot (pot banner), Duryodhana on foot with his mace (sneering), the Kaurava rows "
             "with banners and elephants, Bhishma in white, who raises a hand to bless Arjuna.",
        blocking="All face screen left (toward Arjuna). Drona high in his chariot at right; Duryodhana in front of "
                 "the rows at centre; Bhishma closest, at left.",
        set="The Kaurava front: rank on rank, banners, elephants, hills behind.",
        light=dict(src=(0.15, -0.25), key="#ffe2a8", key_amt=0.12, shadow="#2c3474", shadow_amt=0.30,
                   temp=(0.98, 0.99, 1.04), desat=0.08, glow=0.04, shafts=0.14),
        light_note="The sun is behind the Kauravas: rim-lit, faces in cool shadow, shafts through the banners. "
                   "This side feels colder.",
        shots=[
            (11.5, (1150, -650), 3200, (0.5, 0.5), "Seen through Arjuna's wheel: the Kaurava front."),
            (12.8, (1330, -780), 2020, (0.5, 0.5), "Through the spokes into their world."),
            (13.8, (1470, -850), 1300, (0.60, 0.36), "His teacher: Drona in his chariot (right third, looking "
                                                     "left)."),
            (14.8, (250, -735), 1000, (0.60, 0.36), "His cousins: Duryodhana's sneer."),
            (15.8, (380, -470), 3100, (0.5, 0.5), "His kin: the whole army."),
            (16.9, (-350, -712), 1400, (0.55, 0.38), "His grandsire: Bhishma raises a hand to bless him."),
            (19.5, (-355, -720), 1300, (0.55, 0.38), "Hold on the blessing."),
        ],
        handover="Out through the bow: we were looking at Bhishma between Arjuna's bowstring and bow; the camera "
                 "pulls back to his shaking hands.",
    ),
    "D": dict(
        title="The bow slips",
        time=(17.8, 23.6),
        intent="Collapse. The greatest archer cannot hold his bow.",
        cast="Arjuna (trembling, then sinking), Krishna (still at the reins, watching), Gandiva.",
        blocking="Tight on the hands; the bow slides out in slow motion and leans on the rail; Arjuna sinks to the "
                 "floor and covers his face.",
        set="Inside the chariot; the enemy lines soft behind.",
        light=dict(src=(0.5, -0.6), key="#f6e2c0", key_amt=0.06, shadow="#3a3060", shadow_amt=0.34,
                   temp=(1.0, 0.97, 0.94), desat=0.22, glow=0.0, shafts=0.0),
        light_note="The light goes flat and dusty: colour drains, shadow pools at the bottom of frame as he sinks.",
        shots=[
            (17.8, (40, -760), 1200, (0.5, 0.5), "Out through the bow."),
            (19.3, (60, -720), 1010, (0.5, 0.5), "His hands on Gandiva, shaking."),
            (20.0, (90, -690), 820, (0.5, 0.5), "It slips."),
            (21.2, (-40, -540), 1100, (0.5, 0.5), "Follow it down to the rail."),
            (21.7, (-50, -560), 1100, (0.5, 0.5), "It settles."),
            (22.4, (-60, -700), 850, (0.45, 0.42), "His face as he sinks: I will not fight."),
            (22.9, (-60, -720), 870, (0.45, 0.42), "Hold."),
        ],
        handover="Revolve: the camera circles behind Krishna's head while the field swings past; we come round to "
                 "the reverse angle.",
    ),
    "E": dict(
        title="The teaching",
        time=(23.6, 35.4),
        intent="Warmth and certainty. Krishna is the still point; the sun itself becomes his halo.",
        cast="Krishna (turned to Arjuna, standing), Arjuna (kneeling, then praying).",
        blocking="Reverse angle: Krishna screen left facing right, the sun behind his head; Arjuna screen right "
                 "facing left, below him. Classic over-the-line shot / reverse shot, eyelines matched; Krishna "
                 "framed higher (he is above), Arjuna lower.",
        set="The chariot from the other side, the Pandava lines soft behind, the sun.",
        light=dict(src=(0.25, 0.30), key="#ffd98a", key_amt=0.22, shadow="#4a3a70", shadow_amt=0.18,
                   temp=(1.06, 1.0, 0.92), desat=0.0, glow=0.20, shafts=0.12),
        light_note="Backlight from the sun behind Krishna: gold glow wrapping him, Arjuna lit from the front by "
                   "it. The warmest scene in the film.",
        shots=[
            (23.6, (-60, -880), 1370, (0.5, 0.5), "Round to the reverse angle."),
            (24.9, (-200, -890), 1000, (0.42, 0.40), "Krishna smiles, the sun a halo behind him."),
            (26.0, (-200, -890), 830, (0.42, 0.38), "Closer: Why grieve?"),
            (27.0, (60, -700), 870, (0.60, 0.42), "Partha looks up (right third, looking left)."),
            (28.2, (-200, -890), 830, (0.40, 0.38), "The soul never dies."),
            (29.7, (-200, -890), 780, (0.40, 0.38), "Push in."),
            (30.6, (60, -820), 830, (0.60, 0.38), "Show me your true form."),
            (31.9, (60, -820), 780, (0.60, 0.38), "Push in."),
            (32.8, (-60, -820), 1160, (0.5, 0.5), "Two-shot: Then see. The touch."),
            (33.9, (10, -830), 960, (0.5, 0.5), "Divine sight."),
        ],
        handover="Into the eye: push into Arjuna's glowing eye; out of the white, stopped sun.",
    ),
    "F": dict(
        title="Time stops",
        time=(35.4, 40.4),
        intent="Silence. The world freezes; only the light moves.",
        cast="Krishna standing radiant, Arjuna kneeling in awe, frozen armies, birds hanging in the air.",
        blocking="Chariot centre frame from above; the pillar rises from Krishna.",
        set="The field in cosmic colours: cobalt shadows, salmon light, a white stopped sun.",
        light=dict(src=(0.5, -0.2), key="#ffffff", key_amt=0.16, shadow="#1c2460", shadow_amt=0.28,
                   temp=(0.92, 0.98, 1.10), desat=0.12, glow=0.18, shafts=0.16),
        light_note="Cold white top light from the stopped sun; everything below it sinks into cobalt.",
        shots=[
            (35.4, (1560, -150), 1920, (0.5, 0.5), "Out of the stopped sun."),
            (37.0, (1530, 470), 2670, (0.5, 0.5), "Down onto the frozen field."),
            (37.9, (1545, 700), 1920, (0.5, 0.5), "The chariot, frozen."),
            (38.7, (1565, 640), 1780, (0.5, 0.5), "Light rises from Krishna."),
            (39.5, (1610, 100), 1920, (0.5, 0.5), "Up the pillar."),
            (40.4, (1610, -300), 1920, (0.5, 0.5), "Into it."),
        ],
        handover="Climb the pillar of light until it fills the frame; it narrows in G to reveal his body.",
    ),
    "G": dict(
        title="The universal form",
        time=(40.4, 49.2),
        intent="Overwhelm, built in layers: worlds, then arms, then faces, then suns, then all of it.",
        cast="Vishwaroopa: thirty-two arms with weapons, tiers of heads, two fierce faces, the halo of suns.",
        blocking="Perfect symmetry on the centre line; each layer revealed by a tilt or pull, never a cut.",
        set="The void, a curved horizon of the earth at his feet.",
        light=dict(src=(0.5, -0.1), key="#ffe8a0", key_amt=0.18, shadow="#141c50", shadow_amt=0.24,
                   temp=(1.02, 1.0, 1.0), desat=0.0, glow=0.30, shafts=0.14),
        light_note="He is the light source: radiance from the halo, the void falls off to black.",
        shots=[
            (40.4, (0, -1300), 2020, (0.5, 0.5), "Worlds within him."),
            (41.5, (0, -1320), 2130, (0.5, 0.5), "Hold."),
            (42.8, (0, -1500), 3840, (0.5, 0.5), "Endless arms."),
            (43.9, (0, -2000), 2910, (0.5, 0.5), "Endless faces."),
            (45.0, (0, -1900), 4570, (0.5, 0.5), "A thousand suns."),
            (46.6, (0, -1500), 6860, (0.5, 0.5), "The Lord of all."),
            (47.6, (0, -1520), 6740, (0.5, 0.5), "Hold, then dive."),
        ],
        handover="Into the mouth: dive into a burning mouth; out of the same mouth with the armies pouring in.",
    ),
    "H": dict(
        title="Time devours",
        time=(49.2, 55.8),
        intent="Horror and inevitability.",
        cast="The fierce faces, warriors of both armies flying into the mouths, the central face of Time.",
        blocking="Mouths high in frame, the battlefield low; the stream links them.",
        set="The cosmic field below, the form above.",
        light=dict(src=(0.5, -0.05), key="#ff9a5a", key_amt=0.20, shadow="#1a1040", shadow_amt=0.30,
                   temp=(1.08, 0.95, 0.92), desat=0.0, glow=0.22, shafts=0.0),
        light_note="Fire from the mouths above: hot orange key, deep violet below.",
        shots=[
            (49.2, (1900, -1500), 4800, (0.5, 0.5), "Out of the mouth."),
            (50.8, (1900, -1500), 4800, (0.5, 0.5), "All warriors rush in."),
            (51.7, (1860, -1560), 4570, (0.5, 0.5), "Hold."),
            (52.7, (1600, -2990), 2020, (0.5, 0.5), "I am Time."),
            (54.0, (1600, -3000), 1920, (0.5, 0.5), "Destroyer of worlds."),
        ],
        handover="Tilt down from the face of Time onto his golden robe: the same robe, now behind Arjuna.",
    ),
    "I": dict(
        title="Arjuna trembles",
        time=(55.8, 61.2),
        intent="Smallness, then surrender.",
        cast="Arjuna (terror, then bowing in prayer), the form towering behind the chariot.",
        blocking="Arjuna low in frame, the form filling the top: the high-angle feeling of being looked down on.",
        set="The chariot under the cosmic sky.",
        light=dict(src=(0.55, -0.4), key="#e8f0ff", key_amt=0.16, shadow="#141a48", shadow_amt=0.34,
                   temp=(0.93, 0.97, 1.08), desat=0.08, glow=0.15, shafts=0.10),
        light_note="Cold light from the form above; Arjuna in its shadow until the gentle light comes down.",
        shots=[
            (55.8, (100, -1050), 2670, (0.5, 0.5), "The robe pulls back."),
            (57.4, (100, -1050), 2670, (0.5, 0.5), "Arjuna trembles beneath him."),
            (58.1, (-60, -780), 900, (0.45, 0.45), "Forgive me."),
            (59.2, (-55, -760), 980, (0.45, 0.45), "He bows."),
            (60.3, (150, -1250), 2260, (0.5, 0.5), "Be at peace: light descends."),
            (61.2, (300, -1650), 2130, (0.5, 0.5), "It floods."),
        ],
        handover="The descending light floods the frame and shrinks back into Krishna.",
    ),
    "J": dict(
        title="Dharma",
        time=(61.2, 70.0),
        intent="Resolve and release: the hero restored, the war begins.",
        cast="Krishna (gentle again, then back to the reins), Arjuna (rises, takes Gandiva, draws, releases), the "
             "team, both armies.",
        blocking="Two-shot on the chariot; Arjuna rises into the frame; the draw is framed low and heroic; the "
                 "chariot charges toward the Kauravas.",
        set="The battlefield in day again.",
        light=dict(src=(0.9, 0.1), key="#ffd890", key_amt=0.22, shadow="#4a3c78", shadow_amt=0.18,
                   temp=(1.06, 1.0, 0.92), desat=0.0, glow=0.12, shafts=0.12),
        light_note="Golden light from the right, the direction of the charge: hope.",
        shots=[
            (61.2, (1590, 610), 1010, (0.5, 0.5), "The light shrinks into Krishna."),
            (62.4, (1470, 470), 900, (0.45, 0.40), "Rise, Arjuna."),
            (63.5, (1490, 480), 820, (0.45, 0.36), "Gandiva, low and heroic."),
            (64.6, (1500, 480), 780, (0.45, 0.36), "It sings."),
            (65.7, (1600, 520), 1200, (0.5, 0.5), "Dharma."),
            (66.8, (1850, 430), 2020, (0.5, 0.5), "The war"),
            (70.0, (2350, 330), 3100, (0.5, 0.5), "begins."),
        ],
        handover="End.",
    ),
}


def frame_on(subject, height, anchor, W=1080, H=1920):
    """Camera (x, y, z, r) that puts `subject` at `anchor` (screen fractions) with `height` units in frame."""
    z = H / height
    cx = subject[0] - (anchor[0] - 0.5) * W / z
    cy = subject[1] - (anchor[1] - 0.5) * H / z
    return (cx, cy, z, 0.0)


def cam_keys(name):
    return [(t, frame_on(s, h, a)) for t, s, h, a, _ in SCENES[name]["shots"]]


def light(name):
    return SCENES[name]["light"]


def write_md(path="DIRECTION.md"):
    o = ["# VISHWAROOPA: the director's breakdown", "",
         "Ten scenes, one take. Each scene is its own set with its own light; each handover grows out of the "
         "scene.", ""]
    for k, s in SCENES.items():
        o += [f"## {k}. {s['title']}  ({s['time'][0]:.1f} to {s['time'][1]:.1f} s)", "",
              f"**Intent.** {s['intent']}", "", f"**Cast.** {s['cast']}", "", f"**Blocking.** {s['blocking']}", "",
              f"**Set.** {s['set']}", "", f"**Light.** {s['light_note']}", "", "| time | shot |", "|---|---|"]
        o += [f"| {t:.1f} | {note} |" for t, _, _, _, note in s["shots"]]
        o += ["", f"**Handover.** {s['handover']}", ""]
    with open(path, "w") as f:
        f.write("\n".join(o))


if __name__ == "__main__":
    import os
    write_md(os.path.join(os.path.dirname(os.path.abspath(__file__)), "DIRECTION.md"))
