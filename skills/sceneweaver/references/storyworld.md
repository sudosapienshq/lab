# Storyworld

For lyrics, first use [line direction](line-direction.md) and scripts/lyric_film.py. Build a short acted film. A viewer who hides the lettering should still understand the emotional turn. Follow the song direction in directing.md. Use the selected version, passage and latest edits. Preserve user-specified looks, spellings and choreography.

## Two ways to tell it

The City reference covers 15 board panels in 47 seconds. An early pullback changes how we read a worried face. A familiar street darkens, then the same neighbourhood catches sunrise. Sideways travel brings energy back. A final high angle reveals the larger pattern behind the smile. Keep one geography and change the light, blocking and scale when a lyric revisits a memory. Give the audience an object or landmark they can find again.

The Sky reference covers 18 panels in 74.4 seconds. The set can change from line to line. At roughly 12–16 seconds climbing gives way to a shared seat. Around 53–61 seconds flight gives way to solitude. Returning to the same shape with a person missing carries the meaning. Use a consistent cast, motif and light direction across impossible spaces. For a new story invent a different visual metaphor.

The templates separate sets, cast, time-based acting, lens moves and word cues. City uses continuous tracks. Sky isolates sets and directs individual scenes. Reuse these principles in Sceneweaver. Do not import the reference songs, actors, lettering, frames, or shot sequence. Neither example dictates song choice, duration, or palette.

## Plan, then animate

1. Pin the passage and name the change in plain language. Decide who wants what, which object changes hands or meaning, and what the viewer learns in the last shot. For Nightcall, one possible idea is a driver watching an unanswered call travel as a pulse of light through empty parking levels. For Iktara, a breeze might carry a loose thread through a sunlit courtyard until two hands finish a stitch. Build the actual architecture, props and gestures for that choice. Neither needs a default rooftop or clouds.
2. For each phrase record its number, start and end, supplied words or instrumental beat, meaning, place, face before and after, action, camera and transition. Keep one dominant action. Let a repeated line reveal a consequence. A held line can play through several gestures. Use the references' roughly three to four seconds per panel only for early planning.
3. Lock hair, wardrobe, relative height, handedness, screen direction and prop ownership across cuts. Start with an expressive face or unfinished action. Lead a movement with the eyes, shift weight, bend a joint, settle the object and hold the reaction. A raised inner brow reads as worry. Check blink frames separately. On two-shots move outer arms when possible. Show transfer in a pair shot, then cut close for recognition.
4. Use a slow push or arc while the subject acts. Motivate the cut with a look, a passing object or a light change. Use the short directional pan selectively and land before important words. Match direction and equivalent silhouettes on the two sides. For a loop return the prop, gaze, exposure and camera velocity to the opening. For a narrative ending hold the consequence.
5. Render one numbered still per shot. Pair it with the full line, time and action notes as a compact key. For requested board review stop there. When revising a numbered scene preserve the other entries, regenerate the board and inspect neighbouring cuts. For an end-to-end brief review the board internally and continue unless the user requested approval.
6. Use supplied words for spelling. With provided audio, compare vocal and full-mix attacks where available and spot-check ambiguous words. Subtract the excerpt start, add any lead-in and use absolute reel seconds. With no timing label the draft approximate. Keep lyric requests active even when the user adds the song later. Never substitute scenery labels. Check Hindi shaping with RAQM and Noto Sans Devanagari, including conjuncts. Use a bold Latin font for English or Hinglish. Shape whole words before making blocks. Choose the material and the lens together. Follow the surface wherever it belongs in the shot. Emphasize one word with colour, protect its contrast from bright props and leave enough time to read after assembly.

## Optional light handoff study

This compact blocking study uses a suspended strand of lights for test type. Use the environment in directing.md with fontconfig, DejaVu Sans Bold and Noto Sans Devanagari Bold. R is the installed skill folder. Start with this original silent blocking exercise in plan.json. It follows one light from a rooftop into open sky. Replace the beat and build new geometry and acting in a working copy for real commissions.

```json
[
 {"end":2,"world":"city","shot":"left","action":"wait","faces":["sad","neutral"]},
 {"end":4,"world":"city","shot":"pair","action":"offer","in":"right"},
 {"end":6,"world":"sky","shot":"right","action":"catch","faces":["smile","hope"],"in":"up"},
 {"end":8,"world":"sky","shot":"wide","action":"release","faces":["smile","smile"]}
]
```

```sh
python "$R/scripts/storyworld.py" plan.json board.png --sheet --width 270
python "$R/scripts/storyworld.py" plan.json proof.mp4 --width 360
python "$R/scripts/check.py" proof.mp4 proof.jpg
python "$R/scripts/storyworld.py" plan.json final.mp4
python "$R/scripts/check.py" final.mp4 final.jpg
```

- Each shot starts at the previous end, beginning at zero. Use cumulative end seconds, at least half a second apart. Output defaults to silent 1080×1920 H.264 at 30 fps. Choose fresh filenames.
- The example lists all starter shots and actions. Faces are left then right. Hope turns worry into a smile. Optional in values are cut, left, right, up or down. Orbit is total radians and push is a fractional change in distance. Use negative push to pull back. Optional light is a three-item array of six-digit RGB hex strings without hashes for sky top, horizon and fill. Set ink and accent similarly.
- To test type in shot two only, merge `{"text":"One small\nlight","onsets":[2.32,2.71,3.18],"focus":2}`. Replace test words before production. Onsets apply to whitespace-separated words across both rows. Focus counts from zero. Without onsets the phrase arrives together. Allow at least 0.25 seconds before the exit, preferably more. Split long lines. Use --font only for a font covering all requested scripts.
- For custom work extend setbuild for places, player for silhouette and joints, and sample for prop trajectories, light and framing. Register any new values in plan validation. Drive motion from absolute time or shot progress, seed set details consistently and keep each shot independently seekable. Check wrist contact and gaze throughout any handoff. Give emissive props a local light. Keep clouds, particles and rails away from faces.
- Review one decoded frame per second plus both sides of each cut, word onset and emotional peak. Check the first, middle and last timed words against supplied timing. Review at phone size for flicker, missing marks, clipping and Instagram controls. Inspect flagged cuts and flat frames, and confirm the duration within a frame. Report the actual music entry time and whether sync was measured. A silent Storyworld has no needle effect.
