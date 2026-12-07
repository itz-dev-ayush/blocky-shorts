# Blocky Shorts: automated Roblox-style story Shorts

Code-rendered vertical (9:16) "In this town..." story Shorts. Everything is drawn in code (Remotion + three.js), with offline narration (Kokoro) and word-timed captions. No footage, no Roblox Studio.

## Layout
- `bell_town/` - the example story "In this town, the bell rings twice": script, shot list generator (`make_story.py`), cast, word timings, build scripts.
- `character_engine/` - Roblox-style character builder (`roblox.tsx`) and a lineup test stage.
- `docs/PROBLEMS_AND_FIXES.md` - what went wrong and what we changed.

## Pipeline
1. Write `script.txt` (one rule, three places, a twist).
2. `python tts_kokoro.py script.txt narration.wav words.json` for voice and word times.
3. `python make_story.py` writes `story.json`; each shot is anchored to a spoken word.
4. `npx tsx scripts/build-video.ts` then `npx tsx scripts/storyboard.ts` and render stills first.
5. Render in resumable 60-frame chunks, join with ffmpeg, mux the voice.

## Status
Work in progress. Nothing is auto-uploaded: posting needs explicit approval of the exact text and time.
