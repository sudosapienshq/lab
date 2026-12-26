# Acting for a small screen

## Plan one decision at a time

For each line record the stimulus, what the character thinks it means, the target of their gaze, what they choose to do, and the effect on the partner or environment. Place the discovery, main gesture, and release against specific syllables. Carry the last pose and line of sight into the next angle. A repeated line can change from a question to an invitation through a change in who initiates contact.

For a reference, study the anticipation, peak and recovery on both a close shot and a full figure. Note when the pupils move relative to the head, where the weight rests, which hand forms the silhouette and what stays still. Preserve the current film's identity. Adapt the acting principle to the emotion of this song.

## Rehearse the face

- Pick a point of attention. Both eyes track it together. Let the gaze arrive first, followed by an asymmetric brow change, a small head turn and a response from the chest. A surprise can interrupt the sequence. Keep one expression long enough to read.
- Use upper lids to narrow the visible eye, with the iris and catchlight contained inside it. Shape the closed lid according to the feeling. Time a blink to a thought or a change of attention. Keep the decisive recognition visible.
- Animate both mouth corners, opening, teeth and lower lip independently. For a laugh, lift the cheeks, narrow the eyes, open the jaw in pulses and let the shoulders settle on the exhale. A restrained smile may only change one corner. Avoid constant lip movement.
- For shyness, let a glance escape, catch the other person's eye, drop behind a foreground detail, then risk a second look. Give the partner a separate beat to understand and respond.

## Rehearse the body

- Anchor the support foot in world space while the pelvis crosses it. Check heel lift, knee bend and weight transfer. Counter-rotate the rib cage, lead with the shoulder and pass movement through elbow, wrist and fingers. Keep wrists connected and thumbs on the correct side. Check palm readability against the face, costume and background.
- Give a dance turn a small wind-up, a planted pivot, a gaze that finds the destination early and an uneven recovery. Let the hem, braid, scarf and jewellery follow with different delays. Do not let cloth pass through the hands or floor.
- In a duet, let a reach wait for the other person's response. For an embrace, open the arms, close the distance, establish contact, then release tension. Offset eyelid closure and breathing between partners. Keep hands on the appropriate shoulder or back through the camera move.
- Use a closer angle only while a reaction earns it. Preserve headroom and the full curved inscription. If space is tight, time the push before the whole phrase settles or move the action within the set.

## Implement and verify

The acted renderer imports scripts/acting.py. Its cue function returns gaze, brow, smile, jaw, lid closure, head pitch, roll and torso twist. The features function draws the expression in head coordinates. The gesture function controls shoulder-to-finger chains. Contact poses in player own the prayer, flute and partner interactions. The keys helper interpolates normalized shot times. Convert an absolute accent to (accent minus shot start) divided by shot duration. Retune the defaults in a working copy to the actual passage.

If a separate motion timeline drives the cast, sample the native timeline at delivery fps with deterministic seeks, then feed those values into the same joint and prop transforms. Verify adjacent samples during a turn and seek backwards to check repeatability. When using OpenMotion, distinguish a native cloud project from a local Hyperframes timeline. Keep existing word onsets and audio fixed for comparisons.

Check a moving proof with the sound muted and words temporarily hidden, then with the full scene restored. Inspect the gaze shift, half-closed lid, wrist silhouette, hard plant, contact, release and cut on either side. Reframe clipped lyrics and fix occlusion in the pose before rendering. Compare revisions at matching timestamps, speed and size. State what changed and what still looks stiff. Save a silent Instagram master and preserve any requested synced preview.
