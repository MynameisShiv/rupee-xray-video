---
name: rupee-xray-studio
description: Make a Rupee X-Ray Reel/Short (Hinglish money-explainer video) with the Microsoft Madhur voice and house style. Use for any Rupee X-Ray video.
---
# Rupee X-Ray studio
25-50 s, 1080x1920, 30 fps Hinglish videos that put one everyday Indian thing under an X-ray and show where the rupee goes.

## Steps
1. Copy `assets/` to a new work folder and run `bash setup.sh` there (fonts, Playwright, ffmpeg). `page.html` there is the finished SCAN 002 (Tirupati hair): the worked example.
2. Research with Firecrawl. Open every page a number comes from. Never invent a number; show source and date on screen; say when the calculation is ours or the data is old. No stock tips, politics or mockery of any faith.
3. Script: 6 scenes, about 110 words, Gen Z spoken Hinglish, hook in the first line. Write narration in Devanagari plus English words, numbers spelled out, one string per scene, into `scenes.json`.
4. Voice (since 19 Dec 2026, approved by Shivi): `python3 edgevoice.py normal` or `python3 edgevoice.py deep`, alternating between videos. Free Microsoft Madhur voice; makes `voice.wav` and `durations.json`, which time the picture, and word-timed captions if `cap.txt` exists. If it fails, say so and stop short of posting; use no other voice. `voice.py` (the Sarvam clone) is kept only in case Shivi asks for it again.
5. Picture: in `page.html` change the SCAN number, `CAP` (Roman-script captions saying the same words as each scene), `HEAD`, `SRC`, and redraw the six functions in `sc` for the topic. Keep `base`, `caps`, colours (dark teal, cream, amber #FFB21E, teal #A8EDE6), Anton headlines, Poppins captions. Charts to scale, new drawings every time, no logos. Keep `<meta charset="utf-8">`. In `audio.py` move the `hits`/tick times to the new reveals.
6. `python3 render.py test 2 9 15 ...` and LOOK at the frames (overlaps, empty starts, ₹ sign). Then `bash finish.sh "Rupee X-Ray NNN Topic.mp4"` and look at a contact sheet. Check captions match the voice.
7. Show the video. Schedule only what Shivi approved, with sources in the caption and the AI-generated label on.

## To finish SCAN 002 (Tirupati hair)
`page.html` and `scenes.json` are already that video: do not redraw or rewrite. Copy `assets/` to a work folder, run `python3 voice.py scenes.json VOICE_ID`, then `bash finish.sh "Rupee X-Ray 002 Tirupati Hair.mp4"`. Needs ffmpeg, Python numpy and playwright with Chromium, and the Anton and Poppins fonts; install what is missing. Move the sound hits in `audio.py` to the new scene times, check captions match the voice, look at frames, show the video, do not post it.
