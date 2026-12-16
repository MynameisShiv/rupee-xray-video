# Rupee X-Ray — text-only Reels (no voice)

Music-driven, black-and-white kinetic-text Reels/Shorts with a rare pop of colour.
Every episode has its own visual format and its own track.

**Finished videos** are not in git. They live in GitHub Releases
(one release per batch): https://github.com/MynameisShiv/rupee-xray-video/releases

## Layout

| Path | What it is |
|---|---|
| `fx.py` | Shared toolkit: text masks, blitting, easing, grain, ffmpeg encoder (loudnorm −14 LUFS), `make_music()` that lands a track's drop on the video's reveal |
| `render.py` | JSON-driven kinetic-text renderer (EP01–EP03 v1) |
| `music.py` | Synthesised beats (used before the Pixabay library) |
| `analyze_lib.py` | Analyses the music library → `music/library.json` (BPM, drops, per-second energy) |
| `episodes/` | One renderer per episode (EP02–EP13) plus JSON specs for EP01–EP03 |
| `music/library.json` | Analysis of the Pixabay tracks. **The MP3s themselves are not stored here** (Pixabay licence: no standalone redistribution). Keep them in `music_lib/` locally. |
| `fonts/Caveat.ttf` | OFL font used in EP11. Others: Montserrat, DejaVu Sans Mono, Inter (system fonts) |

## Render one episode

```bash
pip install --break-system-packages numpy pillow opencv-python-headless librosa
# put the Pixabay MP3s in music_lib/ and set LIB in fx.py to that folder
python episodes/ep07_vault.py        # writes the MP4
```

Output: 1080×1920, 30 fps, H.264, AAC. Archive copies are re-encoded at CRF 24 (~14 MB each).

## Episodes

| # | Title | Format | Track | Sources |
|---|---|---|---|---|
| 01 | Food Order Math | Kinetic text | Synth beat | Own math |
| 02 | Karur AI Workers | CCTV bodycam HUD | Synth drone + heartbeat | Getty / Forbes India |
| 03 | RBI Hike EMI | Thermal receipt + red stamp | Countdown trailer | CNBC (RBI +50 bps to 6%, 4 Dec) |
| 04 | $500bn Trade Deal | Shipping containers | Battle-after-battle epic trailer | CNBC, PIB, US Census |
| 05 | Meta Muse AI | WhatsApp-style chat | Summer music | Meta newsroom |
| 06 | Rupee 97 → 92 | Split-flap board | Ethnic trailer | TOI, Rediff, Bloomberg survey |
| 07 | China Gold Race | Gold bar stacks | Mystery secret | World Gold Council, Euronews, Reuters |
| 08 | Save 20 Percent | Salary slip → jars → SIP chart | Motivation 617080 | Mint, Wealthy |
| 09 | Army AI Translator | Radar HUD | Darkness mystery | Defense Post / PTI |
| 10 | Goa Cyber Fraud | Fake-site browser tabs + BLOCKED stamps | Energetic motivational | Indian Masterminds |
| 11 | Parle-G Shrinkflation | School notebook doodles | Sub_clair energetic | Juggernaut |
| 12 | AC 18° Myth | AC remote LCD + meter | Sub_clair energetic sport | PIB / BEE FAQ |
| 13 | Namak Limit | Masala dabba + kitchen scale | Motivation background 617070 | WHO, ICMR-NCDIR |

Captions and schedule live in Buffer (Instagram @rupeesxray, YouTube "Rupee X-Ray").

## Rules

No copied content, no invented stats, every number sourced. Free tools first; never buy anything without Shivi's OK.

## Reading pace (since 16 Dec)

Every line must stay on screen for at least **0.6 s + 0.25 s per word** after it has fully appeared.
`fx.py` supports frame holds: `HOLDS="t1:d1,t2:d2" python episodes/ep07_vault.py out.mp4` freezes the
frame at script time `t` for `d` extra seconds (grain keeps moving), and `make_music` re-times the track
so the drop still lands on the reveal. The holds used for each episode are in `episodes/holds.txt`.
EP02 stretches its typed segments itself; EP03 adds whole bars (`PX`) so it stays on the beat.
