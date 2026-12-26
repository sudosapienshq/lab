---
name: sceneweaver
description: Create vertical 3D voxel animations, looping music visuals and cinematic Instagram reels. Direct each line by its meaning and build lyrics into the physical world of the song. Use for miniature worlds, animated Hindi or English typography, a pixel-art night drive on a turntable, a moving-camera travel sequence, or Storyworld character-led lyric films with numbered storyboards, City and Sky settings and word-by-word acting cues. Supports silent edits, needle-drop sound effects, reference reels and music the user adds later in Instagram.
---

# Sceneweaver

Direct and render an original short film that works with the sound off. Deliver a video when asked to make one. For ideas, options or a storyboard only, stop at the requested stage.

## Start with the selected song

Apply this to every scene, including railway, turntable, Storyworld and custom films. Before choosing a template, identify the song, version and intended passage from context. Treat a change of song as a new art direction pass. Keep the user's explicit constraints, including any recurring mechanism, timing or exclusions. When the user instead wants a song for an already approved scene, match its existing imagery and motion.

1. Describe the passage's emotional tension, sonic texture, energy curve and sense of space in one sentence. Use supplied audio or user descriptions when available. With only a familiar title, frame the interpretation as a creative choice. For an ambiguous song or substantially different remixes, ask only for the missing version or feel if needed. Never claim to have measured a title.
2. Follow the song-to-scene process in [the directing guide](references/directing.md). Decide what is inside the room, outside the window and on the moving miniature together. Carry the idea through architecture, practical lights, surfaces, weather, props, subject, camera, reveal and ending. Remove incompatible defaults. Let absence of buildings be a valid choice.
3. Implement the choices in geometry, lighting and animation before rendering. If the templates do not fit, build a new scene in the working copy. Check a muted opening, midpoint and peak against the intended emotion. If changing the track would leave the same scene with different colours, revise it. Give the user a short reason connecting the chosen visuals to the song.

## Direct every lyric as part of the scene

Apply [line direction and in-scene lettering](references/line-direction.md) across all routes whenever a song passage or lyrics drive the film. Read it before storyboarding. These rules take precedence over starter layouts.

1. Interpret the whole passage, then direct one distinct visual beat per line, including repeats. State the subtext, who acts, what changes, who responds and how the consequence carries into the next line. Animate the meaning through gaze, gesture, weight, camera and a responsive environment. A camera drift or two idle characters cannot carry a line.
2. Every visible lyric belongs to something in the story. Choose its physical source and reveal before framing. Shape the words in the same local coordinates as the surface, material or moving phenomenon. Let them share its curvature, depth, perspective and motion. Never default to a text label, fixed upper third, overlay, generic sign or viewer-facing panel. Colour and ornament alone cannot integrate the words. Keep word timing tied to the supplied performance.
3. Test every beat twice. Hide the words and check that the action still conveys the line. Move the camera and check that the words stay attached to their source. Fix any label-like result, clipped word or ambiguous action before delivery.

## Direct the cast

Read [performance direction](references/acting.md) for any character-led film. Rehearse the decision in the eyes, the change of weight and the response of the hands separately. Select an eyeline and a readable silhouette before placing the lens. Preserve the approved cast and lyric surfaces on revisions. For the acted renderer keep scripts/acting.py alongside scripts/lyric_film.py. Check the rendered gestures and their transitions at phone size. Never treat a higher frame rate alone as an acting improvement.

## Find the visual idea

1. Carry forward the latest song, reference, exclusions, setting and audience. When a reference arrives, inspect several frames including the opening, transformation and return. Separate observed details from guesses. If inaccessible, request a clip or screenshots for close matching. Do not pretend to have watched it.
2. Name one concrete thing that changes because of the emotion. Test the idea in a sentence with no adjectives. Example — a record turns, its grooves grow into streets and one car circles the house at the centre. Use an original setting and cast. Avoid mascots, extra plots, signatures, captions and visible code unless requested.
3. Pick a camera rule. For a journey, change subject distance, height and viewing direction. For a mechanical diorama, anchor the camera and make the world move. Keep a clear foreground, middle and horizon. Leave room for faces, words and the Instagram controls.
4. Plan the first half second, the first transformation, the peak and the loop. Give each change a cause. Use a wheel, rail, shadow, reflection or other shape to carry a transition. Keep the opening readable as a cover without a title card. Match pose, velocity and lighting across the seam.
5. Use original, expressive characters when the story calls for them. Animate eyes, weight shifts and a specific physical gesture. Keep moving parts connected. A reference to a visual style does not require reusing any particular character or asset.

## Choose the production route

Read [the directing and rendering guide](references/directing.md) before producing a movie. Use the closest bundled scene as a starting point. For new subjects, adapt a working copy of its geometry, action and camera in the project directory. Never deliver an unrelated stock example with a changed title. Use another 3D renderer when it better fits the brief.

- **Turntable** — scripts/midnight.py. Pick --world neon for the Nightcall interpretation or --world courtyard for the Iktara interpretation. Use scripts/sanctuary.py for the Kun Faya Kun interpretation. These are starting points. Match other selections individually. Default to 54 seconds with one slow spiral, a quiet opening, staggered growth and a held climax. Follow the vinyl timing in references/directing.md. Give the viewer time to discover each change before introducing the next. On a shorter brief, simplify the world and preserve the holds. Establish the room, follow the hand onto the brass tab and lower the stylus at 00:03. Use the short contact effect unless silence was requested. Start the record and meters on contact. Pull back as the hand releases. Let the journey gradually reveal the world behind the subject, then resolve the story at the spindle. Match the material words in the ASCII texture to the setting. Keep the subject legible. No editor panels, captions or visible code unless requested.
- **Hill railway** — scripts/rail.py. Track a train from the window past the engine, then arc back. Keep signage off unless the user requests specific wording. Default to 18 seconds.
- **Storyworld** — use [the Storyworld guide](references/storyworld.md) and scripts/lyric_film.py for acted lyrics. Use scripts/storyworld.py for the simpler City and Sky blocking study. Adapt the cast, action, set and surface to the current song. Build a numbered board from the same timeline used for the film. Let the viewer see the feeling change on a face, then reveal what changed around the character. Use 60 fps for acted lyrics and 30 fps for the simple blocking study. Start music at the first chosen passage frame, normally 00:00. Keep the hand, stylus effect and three-second opening exclusive to requested turntable sequences.
- **New world** — reuse the mesh, motion and export functions. Replace both the setting and the subject behaviour. Follow the reference's camera logic and the user's latest changes even when they differ from a preset.

## Music and words

For Instagram deliver an H.264 MP4 without music. When requested or established in the workflow, also deliver a synced preview from the user’s supplied recording. The turntable includes a brief mechanical sound at 00:03. For a silent version use --silent. Keep other scenes silent by default. Tell the user which sounds are embedded and where to align the music. A song title is sufficient for art direction. Never fetch or reconstruct a commercial recording. Track sound and on-screen words independently. Preserve a prior request for animated lyrics when the user chooses to add audio later. Never fill missing lyrics with a song name, scenery caption, invented verse or demo lettering. If the lines are unavailable, ask once for the excerpt or pasted words. Complete independent work and label any text-free draft as unfinished. For timed railway lyrics, use --cues as described in the guide. For lyric edits use the user's supplied lines or transcribe their uploaded material. Use provided timing or measure it from the supplied file. Without timing evidence, give visual cue points only. Never claim exact sync from a title. Keep silence when audio was provided solely for timing.

For text, compose the full shaped word before making cubes. Check matras, conjuncts and spelling. Anchor the word in the world with depth, readable contrast and clearance from faces. Let it settle for a readable interval, then let the action remove it. Never fill the frame with generic subtitles.

## Finish

For a reference match, compare the prototype with the opening, middle and peak of the reference at the same displayed size. Trace the moving subject relative to the ground, not just the screen. Determine what causes new elements to appear. Sample the reveal once per second and check that regions ahead of the subject stay untouched when the action leaves a trail. Check proportions, surface character, light falloff, camera path, movement order and text as separate decisions. Revise the largest discrepancy before rendering. Inspect a contact sheet at phone size, fix defects, render the movie and run scripts/check.py. Inspect the decoded frames, flagged transitions and loop. Return the finished file, duration, sound status and one practical music cue measured from the export. Describe any material mismatch. Do not publish or send it on the user's behalf.
