# Storyboard

The take is locked: 140.2 s plus 16.2 s of pickup lines, both 15 Dec 2026. The edit reorders them; the times below are edit times.

## The look

A short film, not a lesson card. The picture runs full width in a frame from about y 380 to 1500. The dark band above it carries the scene cards (date and time, mono) and the frame-0 headline, so no text ever lies on the picture. The subtitles sit on their usual baseline at 1460.

The creator brought a director's note: play it grounded, let a cold, huge world carry the scale, and let the faces and the silences carry the cost. The film follows it with these devices:

- **Scale.** The cast is small in big, cold rooms: rows of screens, a long aisle of racks, a glass tower over the river. The camera stays low and wide when the world is in charge, and goes close when a face is.
- **Light tells the time.** The 2003 and 2005 flashback is desaturated and dusty. The July deploy is night blue. The morning is grey daylight. From 9:30 it is red monitor glow, getting stronger. The end is flat and quiet.
- **The floor tilts.** The camera roll leans a degree further at each turn (9:30, the rollback, "getting faster"), then comes back level for the ending.
- **Acting.** There are no big gestures. Eyes stay on the screens, and the gaze and lids carry the fear (`cast/face.py`). Each move plays once. During the backstory nobody moves much.
- **Numbers live in the world.** The loss counter, the inbox and the executions counter sit on monitors in the scene, like props in a film, and are read in close-up. The cost beat is the one exception. There the four numbers take the whole frame on black, one per phrase, as the checkable moment.

One fact correction to the note: Knight's offices were in Jersey City, New Jersey (SEC ¶11), not on Wall Street. "Wall Street giant" in the narration means the industry. The first cut used the river view as the establishing shot, and the creator found it read as any city (16 Dec 2026). The establishing shot is now Wall Street at street level (`street.py`): the green Wall St sign, a columned hall in the manner of Federal Hall with the US flag on its roof, and office towers on both sides. It stands for the market the narration names, so the band over it says WALL STREET; the band changes to KNIGHT CAPITAL on the cut to the trading floor, which looks across the Hudson at Manhattan.

## Emotional journeys

Each character has one arc across the film, and every face is set from the beat it plays in, never at random (`film.py` expression tracks, `cast/face.py` presets). The creator asked for this on 15 Dec 2026.

**Pip: confidence, uncertainty, panic, realisation, silence.**
- Hook (9:31): fear first. He's staring at the numbers, eyes wide, pupils small, brows up and pinched, mouth open. Then on "That can't be us" a forced confidence: a tight smile that doesn't reach his eyes, which keep going back to the screen.
- July 2012 deploy: real confidence. Relaxed lids, an easy smile, proud at rack 7.
- Cut back A (9:37): uncertainty. "All eight… I think." His eyes drop to the floor and the smile goes.
- Cut back B (9:47): the doubt deepens, alone, staring.
- Rollback (9:58): panic. Fast eyes, the mouth tight, speaking too quickly to sound sure.
- "What did you just do?": realisation. Eyes widen, then slowly lower, and he doesn't answer.
- The ending: silence. Lids heavy, no smile, eyes on nothing.

**Mochi: concern, investigation, frustration, alarm, disbelief.**
- Hook: alarm already. She's seen the numbers first.
- Cut back A: investigation. Narrowed eyes, one brow up, and she turns to Pip with the question.
- Cut back C (9:42): concern tipping into frustration, looking at Pip.
- 8:01: she walks past the emails without looking. It's normal for her that morning.
- "Where's the switch?": frustration. Brows down, lids tight.
- "It's getting faster": alarm. Eyes wide, pupils pinned.
- The ending: disbelief. Eyes on Pip, then away. Her last line is quiet.

The ending plays as two people taking in something they can't undo: no gestures, long holds, small breaths.

## Hands and gestures

In VR91 and VR92 the idle move kept the hands at the hips, and on these short-armed bodies the hands sank into the hips and showed between the legs from behind. From VR93 an arm layer (`cast/rigged.py`, `arms`) holds the upper arms out from the body so the hands always hang clear. On speech it lifts the forearms into small open-hand beats timed to the voice. The hands move when someone talks, the way people talk with their hands, and rest when they listen.

The head holds still. Mixamo's idle turns the head about 13 degrees back and forth every two seconds and the walk about 22, so in the first full render both characters rocked their heads the whole film. `rigged.steady` pulls the head and neck to their average over the loop, keeping 6 percent of the idle and 30 percent of the walk. The only head motion left is a small dip on a stressed syllable while someone speaks.

## Sets

1. **Exterior:** Wall Street at street level (`street.py`). The columned hall has fluted columns, weathered stone and the flag. Security bollards line the far kerb, there are lamp posts, and a few people stand on the steps in the cast's coat colours. The office towers have recessed windows and stone belt courses, and morning haze hangs in the street.
2. **Trading floor** (`trading.py`, `skyline.py`, `crowd.py`): three rows of trading benches. Each position has two tiers of screens, a phone turret, a keyboard, a mug, paper and a chair. Other traders stand at the benches, as still copies of the cast in other coat colours. Above are a ceiling grid with light panels, two columns, floor-to-ceiling glass and the wall of chart screens with the ticker band. Through the window is Lower Manhattan as it stood on 1 August 2012, built from OpenStreetMap footprints: One World Trade Center at its August 2012 height with a crane on top, nothing built after 2012, and the crowns of 40 Wall, 70 Pine and Woolworth. The Hudson reflects it. The sun cuts shafts through haze into the room.
3. **Server room** (`servers.py`): eight racks in a line on a raised floor with perforated tiles in the cold aisle, which reflect the LEDs. Each rack has posts, vented 1U and 2U servers with drive bays and handles, and patch cables rising to a cable ladder and a yellow fibre duct. The ceiling carries linear light fixtures, which cast cones in the haze, and a red sprinkler main. A cooling unit stands on the right wall. The left wall has an exit door and the FLAG panel, a steel enclosure with its door open, hazard stripes, the lever and two wires in conduit. Rack 8 has the terminal, a beige CRT with a keyboard, and the old POWER PEG box, yellowed and dusty, with a label-maker strip. The same room plays 2003 (dust, dim) and July 2012 (night).

The first cut's sets read as flat black boxes, and the creator called them mid on 16 Dec 2026. All three were rebuilt that night. The look pass (`look.py`) runs for every shot:
- EEVEE screen-space ray tracing and fast GI;
- volumetric shadows in each set's haze;
- a compositor bloom, a little lens dispersion and a vignette.

Once the market breaks, the camera goes handheld, with a drift of a third of a degree.

## Structure

The film isn't cut in recording order. `audio/edit-plan.json` lays the clips out so the backstory plays as flashbacks interrupted by the crisis. The viewer is never away from the red trading floor for more than about 19 seconds (the July deploy, which ends on the slow dolly to rack 8), and the tension builds three times: the hook, the bell, the rollback. Two pickup lines (`pickups/`) give the characters a discovery and the film a consequence. The edit runs 163.5 s: a 0.35 s lead-in, 146.4 s of speech (the 156.4 s of recordings, with their long inner pauses shortened to 0.3 s), 11.8 s of chosen gaps between clips, and a 5-second end card. Every gap longer than half a second is a named beat in the table below. None are accidental.

A live clock and loss counter sit in the top band for the whole film, in the present scenes and the flashbacks alike. Each cut back to the floor lands a few minutes later, with the counter deeper. The counter runs at the average rate, $460 million over 45 minutes ($10.2 million a minute), and the end card says it is an average.

## Shots (edit times)

| Time | Clip | Picture |
| --- | --- | --- |
| 0.0 to 6.8 | Narrator: "This Wall Street giant is bleeding money…" | Frame 0 (see above): Pip at the trading desk, red candlesticks plunging, the ticker band, Lower Manhattan through the window. Clock `9:31`. Slow push. |
| 6.9 to 12.4 | Mochi: "…there's no button to stop it!" | Mochi at the next desk, the ticker red behind her, alarms strobing. |
| 12.5 to 16.1 | Pip: "That can't be us…" | Pip, sure of himself, the red charts out of focus behind. |
| 16.5 to 30.9 | Narrator: "It's the first of August, 2012, at Knight Capital…" | Card `KNIGHT CAPITAL · 1 AUGUST 2012`. Dawn over the Hudson, Manhattan across the water, the glass tower in front. The trading floor wide, then a push until Pip and Mochi are small in it. On "nine years", a dolly down the dark server aisle toward rack 8. |
| 31.5 to 41.8 | Flashback: "In 2003…" | Card `2003`, desaturated, dust. The POWER PEG box slides into rack 8, its lever drops to OFF, its light dims, and the cable stays in. |
| 42.3 to 48.0 | Cut back A: Mochi: "Pip, how many servers did you put the new code on?" Pip: "All eight… I think." | Smash cut to red. Clock `9:37`, counter about -$71M. Mochi turns to Pip in a tight two-shot. Pip's eyes go from her to the floor on "I think". The camera tilts 1°. |
| 48.6 to 57.5 | Flashback: "Two years later, someone moved the check…" | Card `2005`. Physical first: a red STOP block is unplugged from the POWER PEG box and carried away, and the box keeps its cable. Then one line on rack 8's terminal, readable at a glance: `stop()` with a strike through it under the label `POWER PEG`. Nothing is tested, and the screen sleeps. |
| 56.4 to 57.9 | Cut back C, silence, a planned beat | Clock `9:42`, counter about -$122M. Mochi on the phone, one hand over her other ear, looking at Pip. Tilt 1.5°. |
| 57.9 to 65.9 | "In July 2012… they reused Power Peg's old flag." | Card `JULY 2012`, night blue. One idea in one frame: a big lever labelled `FLAG` at the top, with two wires below it, `NEW CODE` (green) and `POWER PEG` (amber, still connected). On "reused", the lever lights. No other syntax on screen. |
| 66.2 to 70.1 | Pip: "That's the new code copied to every server…" | Pip walks the aisle with a laptop. Racks 1 to 7 click green one by one, and he stops proud at rack 7, with rack 8 dark behind him. |
| 70.5 to 76.9 | "There were eight servers… the report never says why." | A slow dolly past the seven green racks to rack 8 on its old amber light. Stillness. |
| 76.9 to 78.8 | Cut back B, silence, a planned beat | Clock `9:47`, counter about -$173M. Pip alone at his desk, face lit red, staring. Only the heartbeat score. Tilt 2°. |
| 78.8 to 90.1 | "At 8:01… nobody acted on a single one." | Card `8:01 AM`. Mochi's monitor in close-up: "Power Peg disabled" emails stacking to 97. Mochi walks past with coffee, eyes elsewhere. |
| 90.1 to 91.1 | The bell | Card `9:30 AM`. The stock exchange's opening bell rings in silence. |
| 91.1 to 104.2 | "At 9:30, the orders came in with the flag set to yes…" | In the server room all eight flag lights flip to YES. Seven pulse green. Rack 8's box wakes red and fires light along the cables out of the room. The floor's charts flip from green to red, and the executions counter starts. |
| 104.4 to 113.1 | Mochi: "…where's the switch?" Pip: "…let's roll back" | Tighter, faster cuts in red. Pip types. Clock `9:58`. Tilt 3°. |
| 113.4 to 123.0 | "They took the new code off the seven healthy servers…" | The aisle, wide, in slow motion: racks 1 to 7 lose their green, their flags still say YES, and one by one, like dominoes, all eight turn red. |
| 123.2 to 126.5 | Mochi: "Pip, it's getting faster. What did you just do?" | Mochi in extreme close-up, red. Pip's face falls. Tilt 4°. |
| 127.1 to 139.0 | "When it finally stopped…" | Black. One number per phrase at the largest size: `212 orders`, `4,000,000 trades`, `397,000,000 shares`, `-$460,000,000`. Clock `10:15`. |
| 139.0 to 139.9 | Silence, a planned beat | The breath between crisis and aftermath. The score stops dead on the last number and a single low boom decays. Black fades up to grey over 0.9 s, and the camera comes back level. |
| 139.9 to 147.8 | Pip: "All of that…" Mochi: "And code nobody deleted…" | The camera back level. Grey light on a quiet floor, frozen red screens. Pip and Mochi stand still, small in the room. Hold on Mochi's face. |
| 147.8 to 149.2 | Silence, a planned beat | Hold on Mochi's face after her line, no score. Then a cut to the empty server room. |
| 149.2 to 158.5 | Narrator: "Less than a year later, Knight Capital no longer existed on its own…" | A slow push into rack 8 in the empty server room. The POWER PEG box's light goes out on "nobody deleted it". |
| 158.5 to 163.5 | — | Smash cut to black and silence. End card: delete dead code, never reuse a flag, let a script check every server. "Based on the SEC's 2013 order (Release 34-70694). Characters are fictional. Loss counter shows the average rate." |

## Sound

The ElevenLabs Music score is made to the film's exact length in sections:
- a low pulse under the hook;
- near silence in the flashback;
- a slow build to 9:30;
- a hit at the bell and a second at the rollback;
- a cut to silence for the ending.

It ducks under every line. Foley sits on top: alarms, keys, the opening bell, the email ping, and a click as each rack turns.
