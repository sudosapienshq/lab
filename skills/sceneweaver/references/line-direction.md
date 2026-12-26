# Direct a lyric film

Use this for every Sceneweaver lyric request. Keep the meaning test for text-free song visuals too. Never invent lyrics when the user only wants imagery.

## Start with a story

Read the whole supplied passage before splitting it. Identify the speaker, addressee, desire, obstacle, emotional turn and final choice. Distinguish a memory, an imagined future and a present action. Connect the opening and ending with a specific motif whose meaning changes. Use the chosen recording to time the film. Treat a song change as a fresh interpretation, including the architecture, weather, light, movement and materials.

Write a numbered directing plan for every line, including repeats. Record the exact words, time window and onsets, what the speaker really means, the character's starting and ending emotion, one visible action and consequence, the physical lyric surface, what reveals the letters, the lens move and what carries into the next shot. For an instrumental passage retain the action and omit lettering.

Each line earns a distinct visual beat. A new set is appropriate when the metaphor or time changes. A continuous scene works when the next action changes the situation. A repeated question might first go unanswered, then elicit a look, then provoke a decision. Give the answering character time to react. Avoid a sequence of unrelated illustrations. Build new scenes when the song demands them.

## Let the world write

- Identify what physically makes the words possible before composing the frame. Use a surface already needed by the story. A hand wipes condensation from a window, a passing headlight exposes an inscription, the dancer's step disturbs words reflected in water, or two halves of a bridge meet to complete a thought. A label pasted onto a newly introduced sign fails this test.
- Model the glyphs in the local coordinates of the material. Share its origin, mesh curvature, deformation, perspective, depth, light and motion. For moving surfaces use the same time function for both. For particle lettering let the event generate the actual strokes. The action should reveal, transform or remove the phrase. Reserve captions for explicit requests. Avoid a fixed screen region, camera-facing panels, generic outlines, floating karaoke text or a decorative border around a subtitle.
- Compose the shot around the action and the words. Move the lens to discover the writing, let it settle through the stressed word and clear it with a motivated event. A nearby object can briefly pass in front during an entrance. Keep all words unobstructed during the reading interval. When space runs out, reframe, use another surface or split at a natural phrase boundary. Preserve full shaped words, punctuation, script and user spelling.
- For a turntable, bind a phrase to a real moving part, such as illumination travelling down a street revealed by the stylus. Keep the existing 00:03 cue unless directed otherwise. For a train, choose an event such as steam clearing a window or evening light travelling across painted carriage lettering. The train or country outside must react to the line. Never leave the stock mechanism unchanged for a new story.

## Animate the cause and response

Lead with the eyes. Let the head follow, then shoulders, weight transfer and hands. Plant the supporting foot. Follow through in fabric, braid and particles. Give a wave, glance, laugh and embrace different rhythms. Show hands in contact, a joint bend, a small settle and the reaction. Time the moving environment to the gesture. A ripple begins on footfall. A lantern lifts as the hands release. Let camera direction carry the eye between shots. Preserve spatial continuity through an emotional hold. Use quick pans only for motivated shifts. Check both sides of each cut, the shutter blur and any fast-moving edges.

## Reusable implementation

Use scripts/lyric_film.py as the primary worked renderer for acted lyrics. It includes the animated cast, evolving sets, light and shadows, moving camera, object-space lettering and transitions. The agent directs and implements the film. The renderer does not infer meaning from strings. It requires an explicit scene choice and a written interpretation for every shot. Treat the examples below as techniques. Do not force a new song into this cast, these settings, their order or a twelve-shot duration.

| Scene key | Visible change | Where the words live |
|---|---|---|
| lantern | Wish turns to hope | Curved paper carried upward |
| prayer | Hands meet, head bows, lamps ignite | Woven floor runner |
| blossom | A blessing arrives and flowers open | Flowering canopy |
| doorway | Doors part and a face appears | Curved entrance |
| anklets | A step causes a splash | Rippling water |
| lotus | A turn shifts weight and trails cloth | Circular dance floor |
| garden | A shy look emerges through flowers | Flowering hedge |
| laughter | A smile opens into laughter | Rising heart particles |
| flute | A call travels through the night | Crescent beneath the player |
| bridge | Distance closes as the span forms | Moving bridge pieces |
| embrace | Hands reach and arms close | Fabric wrapping the pair |
| clock | The clock slows while the pair holds still | Inner dial |

The following small test uses original words and illustrative onsets. Keep it out of user films. The first request for connection is answered by a step, then an embrace.

```json
[
  {"scene":"bridge","meaning":"She asks him to cross the distance and they walk to meet.","end":3,"text":"पास आओ","onsets":[0.84,1.56]},
  {"scene":"embrace","meaning":"He answers by holding her and she relaxes.","end":5.5,"text":"Stay here","onsets":[3.2,3.78]},
  {"scene":"clock","meaning":"They choose this moment and time stands still.","end":8,"text":"Just for now","onsets":[5.78,6.19,6.55]}
]
```

Use the dependencies in directing.md. Install Fraunces Bold and Bold Italic for the Latin reference look, Noto Sans Devanagari Bold and RAQM for Hindi. Use --font for a specific compatible font. Set R to the installed skill folder. In a fresh project directory use a working copy when editing choreography or geometry.

```sh
python "$R/scripts/lyric_film.py" plan.json board.png --sheet --width 270
python "$R/scripts/lyric_film.py" plan.json proof.mp4 --width 360
python "$R/scripts/check.py" proof.mp4 review.jpg
python "$R/scripts/lyric_film.py" plan.json final.mp4
python "$R/scripts/check.py" final.mp4 final-review.jpg
```

Specify cumulative end seconds. Supply zero to two rows in text, with a newline for a deliberate break. The arch, lotus, moon, bridge and dial use one continuous curve or span. Omit text on an instrumental beat. Onsets are absolute reel seconds per whitespace-separated word. Omit them for simultaneous phrase entry. Allow at least 0.27 seconds after the last onset and a longer readable hold in the actual film. Optional in values are cut, up, down, left and right. The default render is a silent portrait MP4 at 1080×1920 and 60 fps. Use --fps 30 for a 30 fps delivery. Copy acting.py with lyric_film.py when customizing the renderer. Follow [performance direction](acting.md) for gesture, timing and camera checks. Supply a synced preview from user-provided audio when requested or already part of the workflow. Preserve the silent Instagram export and the actual source cue.

When adapting, use SCENES to associate the action with player, scene, verse and the camera in baseframe. Update all indexed settings together. Change the timing curves and step rate for the supplied passage. Preserve the common transform of a prop and its inscription. Do not reuse these staging choices by changing only the words.

## Before delivery

1. Hide the type and mute the audio. A viewer should be able to describe what changed because of each line. If two lines can swap actions without consequence, revise the weaker beat.
2. Move the camera slightly in a test frame. The words must remain attached to their physical source. If their position follows the screen or removing the prop leaves the same lettering floating alone, rebuild the geometry.
3. Review the numbered storyboard plus moving footage. Check onset, settled word, exit, cut and peak at phone size for every line. Inspect the last word on curved surfaces, the far side of rotating cloth, collisions, glyph shaping, contrast and Instagram controls. Verify the decoded timing against supplied audio. Correct failures before final export.
