# Directing and rendering

## Design a world for the passage

Make these decisions before rendering. Use a short working note. Do not make the user fill in a form.

| Listen or infer | Direct the scene |
| --- | --- |
| Emotional point of view | Pick a protagonist, a destination and one action that makes the feeling visible. Decide what changes by the final frame. |
| Texture and space | Choose a place, era, horizon, street width, density, roofline, facade materials and local details. Let open water, fields or empty sky replace streets when appropriate. |
| Tone and contrast | Name the actual light sources, time, weather and reflective surfaces. Set shadow colour, exposure, glow and accent lights. Carry that light onto nearby objects, the subject and the room. |
| Personal details | Pick foreground objects, clothing, vehicle and material words that belong to this place. Check the view through the window against the world on the record. |
| Energy and phrasing | Plan camera distance, acceleration, stillness, reveal order and the peak. Reserve the most significant change for the emotional turn. Use measured cues only with timing evidence. |

**Two worked directions.** For Nightcall by Kavinsky, interpret the cool electronic pulse as an isolated late drive. Use a cassette on dark wood, a rainy high-rise view, violet shadows, a narrow neon reflection on vinyl and a lone coupe. Let sharp towers rise in its wake. Keep one warm destination. For the female version of Iktara from Wake Up Sid, interpret the intimate voice and acoustic texture as a quiet evening at home. Use a sketchbook, green curtains, hazy sunset, water tanks, low plaster terraces, trees and tiled roofs. Let canopies open gradually with gentler camera moves. Avoid a glowing office skyline. Both retain the user's needle drop.

**New songs.** These examples are interpretations, not a lookup table. Avoid inferring a place from language or genre alone. For example, a sparse passage about distance might have an empty ferry pier, a single moving reflection and a slow pull away. A busier section could reveal passengers and shore lights. If the user requires a vinyl scene, build the pier along the groove and replace the car with the ferry. Update the desk, horizon, texture vocabulary, shader, moving subject, path, reveal and ending together. For rail, adapt world(), camera keys, landmarks, window view and character gestures. Never route an unrecognised track automatically to the neon scene.

**Review.** Check opening, contact, first reveal, peak and return with sound muted. Compare silhouettes even in greyscale. Inspect the direction of shadow and reflection, visibility of the subject, density and speed. If replacing the music with a contrasting track seems equally plausible, change at least one physical feature and one motion choice. Respect a deliberate contrast the user requested.

## Set up

Use Python 3.10+, FFmpeg with libx264, ffprobe, and OpenGL 3.3. Linux uses an EGL context, and Mesa software rendering works. macOS and Windows use the native context. Night drive uses Pillow and a monospace font selected with fontconfig. The railway uses fontconfig and Noto Sans Devanagari Bold, or pass --font with a valid font file. Use Pillow with RAQM for Hindi. Check installed dependencies before installing missing packages in a project environment.

```sh
python -m pip install numpy moderngl opencv-python-headless Pillow
python -c "import moderngl, sys; print(moderngl.create_standalone_context(**({'backend': 'egl'} if sys.platform == 'linux' else {})).version_code)"
```

Set R to the absolute directory containing this skill's SKILL.md. Work in a fresh output directory. Choose one route. Use new file names on each pass. Widths must be multiples of 18. For Storyworld use the separate Storyworld guide, with 60 fps for acted lyrics and 30 fps for simple blocking. For railway and turntable, duration is rounded to the nearest frame at 24 fps. Default to 54 seconds for vinyl and 18 seconds for rail. Both accept 8–60 seconds.

```sh
python "$R/scripts/midnight.py" night.jpg --world neon --seconds 54 --width 270 --sheet
python "$R/scripts/midnight.py" night.mp4 --world neon --seconds 54
python "$R/scripts/check.py" night.mp4 night-review.jpg --needle

python "$R/scripts/midnight.py" courtyard.jpg --world courtyard --width 270 --sheet
python "$R/scripts/sanctuary.py" sanctuary.jpg --sheet --width 270
python "$R/scripts/sanctuary.py" sanctuary.mp4
python "$R/scripts/check.py" sanctuary.mp4 sanctuary-review.jpg --needle
python "$R/scripts/rail.py" hills.jpg --sheet --width 270
python "$R/scripts/rail.py" hills.mp4 --seconds 18
python "$R/scripts/check.py" hills.mp4 hills-review.jpg
```

The railway has no default sign. Use --title only with an explicitly requested title. Sheet mode samples 12 poses. Review the sheet before the full render. Use --width 360 for a fast motion preview when changing paths. Never silently substitute a contact sheet for the movie.

## Adapt the scene

Both templates use X across, Y up, Z towards the viewer. T translates, R rotates in radians around an indexed axis and box takes a parent transform, local centre, dimensions, six-digit RGB and optional emission. Place permanent scenery before the static array is frozen. Rebuild only moving parts in render(u). Seed variation once. Use sin(2πu) or other periodic motion for a clean loop. Keep the last sample one frame before u=1.

**Neon example.** Use travel as the single source of truth for the single-turn spiral. A location q on the record has radius 367 − 268q, with the car, its beams and the kerbs using the same pitch. Change the road shader and the vehicle path together. Each lot begins dark. Let streetlights lead slightly, then grow a foundation and delay the upper storeys according to the lot. Light windows at fixed floor heights. Check that the city develops around the right edge first and stays low near the car and tonearm. Keep the house at the spindle. Use a slow push to the cartridge followed by a pullback to a locked wide shot. Hold the car at home briefly and dissolve back to the room.

**Needle drop.** Keep the selected renderer (midnight.py or sanctuary.py), hand.glsl and needle.py together when copying the scene. Check the projected brass tab against the thumb and index finger at the reach, lift, swing, contact and release. Preserve a tapered profile, joint bends, curled supporting fingers, warm rim light and a cuff that stays attached. Inspect the hand at full resolution and phone size. Avoid glowing skin and visible gaps at the pinch. At 24 fps the needle lands at frame 72 counting from zero. Begin the short mechanical tap, low thump and fading vinyl texture there. Leave the song to the Instagram picker. For a silent request pass --silent to the renderer and omit --needle from check.py.

## Pace the vinyl reveal

Before rendering, write down the one image a viewer should remember. Give it a visual cause earlier in the film. Let the same small light that appeared at the stylus become the final light above a dome, or let one dark window in the city light up when the traveller arrives. Choose a different payoff for each song.

Use a 54-second starting cut. Preserve the music cue at 00:03. Retiming should follow supplied music when available. These are visual beats for a silent music bed, not measured song timestamps.

| Seconds | Direction |
| --- | --- |
| 0–3 | Establish the room. Let the fingers take the lift tab, then hear the contact. |
| 3–7 | Show a single subject and its reflection. Keep the grooves clear long enough to understand what has started. |
| 7–19 | Grow the first few elements in the subject's wake. Allow roughly five to seven seconds per structure, with staggered starts. Light the interiors after the structure becomes legible. |
| 19–36 | Reveal the destination in stages. In the sanctuary, raise the base and colonnade before opening the dome. Use a single gradual push. |
| 36–45 | Slow to a stop. Let the final event transform the room. Give the viewer a clear view for several seconds while small details continue moving. |
| 45–54 | Pull back and release the lights in waves. Restore the opening composition without a jump. |

**Implementation.** Compute the time each location is crossed from the same monotonic travel function used to animate the leading subject. Schedule individual growth in elapsed seconds after that crossing. Using angle alone makes structures jump up when the record accelerates. Delay the second bank of the groove. Preserve contact time and post-contact pacing independently. On a short requested cut, reduce the number of locations, distance or secondary events in a working copy before compressing the timing. Keep one focal action at a time. Avoid rhythmic popping, sudden full-height objects, flashing windows, a camera rushing the reveal and a peak that vanishes immediately.

**Review.** Watch at normal speed, then inspect the needle, first structure, halfway point, final approach, sustained view and seam. Check several neighbouring frames of the quickest build. Verify the location is empty before the subject reaches it. Check the subject remains visible as the world fills. Inspect the fingers and sleeve for texture bleed. Verify decoded contact against 00:03. If the peak is too brief, take time from repeated scenery. Avoid repeating a full animation cycle simply to fill time.

**Letter textures.** Assign a vocabulary to each surface. On this scene the seven atlas bands describe the room, vinyl, house, buildings, car, moon and lights. The shader selects a band where geometry is visible. Keep the alphabet small at phone size and check legibility at full resolution. To adapt this idea to organic objects, assign words per material and animate shape, lighting and secondary motion independently. A different reference for texture need not change the story or add a code panel.

**Rail.** The keys array contains eye XYZ and target XYZ relative to the train. Keep the spline circular. The window leads to a two-shot, bridge, locomotive, sign and returning gesture. Let the viewer follow a colour or object through those scale changes. For a new destination replace world(), the foreground event and colour palette. Change the positions of the camera keys after checking both clearance and silhouettes. In the 18-second edit look for the engine around 7 seconds and the open sky around 11–12 seconds.

**New location.** Design for one physical action first. For a monsoon scene, a drop hits a flooded lane and ripples turn reflected windows into floating cubes. Descend past an umbrella to the water, cross the surface, rise through the reflected street and return under the same umbrella. Build this geometry and path in a working copy. Keep only useful helpers and the encoder. Use the same approach for other briefs. Never imply a new scene already exists as a preset.

## Check

Read the diagnostics as warnings. A low-variance frame may signal blocked scenery. Abrupt changes may indicate a teleport. A near-frozen sequence may indicate a stalled render. Check the final frame against the opening and compare that gap with neighbouring motion. Review faces and text throughout their appearances, not only at the camera keys. Check for flashing edges, floating feet, wheels crossing rails, headlights passing through objects and unreadable lettering. Fix by adjusting geometry and timing before raising resolution. Inspect the result again.

For Instagram music, identify the visible event and its actual offset. Suggest sliding the selected section in the music picker until the desired accent coincides with that event. Do not promise availability of a particular recording.

## Time a silent lyric reel

Always follow [line direction](line-direction.md). Use the acted lyric renderer for the narrative route. The railway example below demonstrates carriage inlay and camera framing only. Change the action and surface for every meaning in the actual film. For the turntable, implement the chosen material effect in the scene shader when the brief includes lyrics.

Separate the audio decision from the typography brief. Set zero at the start of the intended Instagram excerpt. Use the user’s exact words in the requested script. Verify the text against supplied media or pasted lines before rendering. Give each short phrase a meaningful camera or action cue. For example, let a cloud of steam split to frame the words, and let the next word arrive as the train crosses the bridge. Avoid placing the same effect over every camera angle when a scene calls for a different interaction.

Prepare a UTF-8 JSON array. Each object contains start, end, text and optional onsets. Use seconds relative to the full edit. For word-by-word timing, give one onset per whitespace-separated word in order. For phrase timing, omit onsets. Keep cues disjoint and at least 0.28 seconds long. Allow over 0.1 seconds after the last onset. Split a long cue rather than shrinking it. Only use approximate pacing with a clear disclosure when no timing reference exists.

```sh
python "$R/scripts/rail.py" type-check.jpg --sheet --width 270 --seconds 18 --cues cues.json
python "$R/scripts/rail.py" lyric.mp4 --seconds 18 --cues cues.json
python "$R/scripts/check.py" lyric.mp4 type-review.jpg
```

Review each change of words at its actual time. A sparse contact sheet can skip short lines. Confirm that dependent marks stay attached to shaped letters and the last phrase has time to read. Do not ship test text. Verify that the words stay attached to the carriage or other chosen geometry through camera changes. Revise the placement and action in the working copy when needed.

## Neon example review

Compare a still before the city rises with one at peak density. Preserve dark grooves around the cabin. Keep the skyline taller behind the house, and clear the near lane. The record and car must move relative to one another. Keep the warm headlight reflection on the leading side. The texture grid should stay fixed and soften over the focal area. Review window sparkle and fine glyphs after H.264 compression. During quiet frames check the moving crop around the car separately before treating a low whole-frame difference as a freeze.
