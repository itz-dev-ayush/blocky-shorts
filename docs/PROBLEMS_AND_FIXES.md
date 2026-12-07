# Problems we faced and what we changed

| # | Problem | What we changed |
|---|---------|-----------------|
| 1 | Characters looked nothing like real Roblox avatars (feet under the floor, stiff, small heads, calm faces) | Added measured foot grounding, a CLASSIC proportion block, a pure-block R6 mode, flat skin, 1.38x head scale, 1.95x face scale, thicker brows, bigger mouths |
| 2 | Hair was smooth and sculpted, not Roblox-like | Low-poly flat-shaded hair (22 segments, flat colour) |
| 3 | Clothes were flat colours | Added printed patterns: suit and tie, Christmas sweater, plaid, stripes |
| 4 | Lineup characters overlapped | Spread positions in depth |
| 5 | Wrong default video rendered | The `VIDEO` env var is required for kit6 renders |
| 6 | Camera inside a door frame (bell story shot 5) | Moved camera side and distance |
| 7 | Story shots did not match the narration (everyone stood still while the voice said windows slammed shut) | Rewrote the shot list so each line is acted out: running crowd, door and window props, bell, mirror reflection |
| 8 | Storyboard sheet showed old shots because `build-video` failed silently | Camera `shake` belongs inside the camera object, not on the shot; always check build output |
| 9 | Frame names broke sorting (`element-8` vs `element-08`) and a bash printf octal error lost two frames | Zero-pad with Python |
| 10 | ffmpeg concat failed on relative paths | Use absolute paths in the list file |
| 11 | Voice sounded wrong | Use the same Kokoro voice and speed as the Hands Glow video (am_michael, 1.2) |
| 12 | Renders are slow (~3.5 s per frame) | Two parallel workers on 60-frame resumable chunks |
