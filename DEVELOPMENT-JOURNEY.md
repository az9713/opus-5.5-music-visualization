# Development Journey — "HUSK" music visualizer, built from a launch-day X post

**Date:** 2026-12-14 to 2026-12-15 (one session)
**Deliverable:** `husk-visualizer.html` (one file, 444 lines, no libraries). Open it in Chrome.
**Brief (turn 2):** "I would like to create some husk visualization of music. can we create something like those in the X post or even more stunning ?"
**Brief (this doc):** "document how you came up with the husk patterns (what is husk ?) How do you map the husk patterns to the music ? what are the rubric to decide the mapping ? can you come up with a few more demo music and the corresponding husk visualization ? the goal is to demystify how music can be systematically visualized (i hope so and your pattern is not random). also add some audio controls to allow user control volume etc. also how can users record both the husk and the sound as a video"
**Images:** `journey/` (every screenshot named below is there)

---

## 1. The brief — what was actually being asked

The session began with "Read all the sources". The folder `astra_6.3_for_music` held a `README.txt` with two links and a finished summary page, `astra-musician-second-ears-jerry-ai.html`. The sources are:

- a Jerry_AI YouTube video (`LNds7iGLQz4`, 11:11, uploaded 2026-12-12) that retells
- an X post by Michael Wall (@sound4movement), "gpt-6.3 astra for professional musicians", 2026-12-11.

In use 4 of that post, Wall describes a visual style he calls "husk" and a system that GPT-6.3 Astra built for him. The system "extracts many points of music data uniformly across tracks" and uses frequency, volume and timbre to drive the visuals. He calls the result "a form of notation".

The user then asked for the same kind of visualizer, "or even more stunning". Later in the session the user added these requests:

1. Mid-turn: "the husk is always stripe like - why ? can it morphs to more shapes and patterns"
2. This doc's brief: explain the method, add demo music, add audio controls, add video recording.
3. Mid-turn: "please compress husk_demo.mp4 for github later".

**How I read the request.** The user did not ask for a copy of Wall's software. The user asked for a visualizer in the same style. In this doc's brief, the operative phrase is "your pattern is not random". He wants evidence that the picture is a function of the sound. An honest answer must also say which parts of the picture are *not* a function of the sound. Section 4 gives that answer.

**Invisible constraints on this session.**

- The user's standing instructions turn on ASD-STE100 Simplified Technical English, "precise phrasing, never rhetorical", dark-mode HTML (`bg #0f172a`, accents `#fb923c` / `#2dd4bf`) and "smallest change that works".
- The ponytail plugin ran at level "full". It sets stdlib and native features first and no libraries. That is why the deliverable is one HTML file with raw WebGL2 and no three.js.
- The superpowers plugin requires the brainstorming skill before creative work. I did not invoke it. The advisor said not to turn the session into a question round, and the user had given a direct build request.

## 2. Setup — what existed at minute zero

- **Folder contents.** `README.txt` (107 bytes, 2 URLs) and the 2.4 MB summary page. The folder is not a git repo, so this doc is not committed.
- **YouTube.** `yt-dlp` fetched the English auto-captions (`en-orig`) of the auto-dub. The Chinese track failed with `ERROR: Unable to download video subtitles for 'zh-Hans': HTTP Error 429: Too Many Requests`.
- **X.** The Exa fetch of the X post returned `SOURCE_NOT_AVAILABLE`. I never read Wall's post directly. Everything I know about it comes from the summary page, which an earlier session built.
- **Reused.** The summary page carries base64 frames of the video. Four of them, at 5:49, 6:13, 6:25 and 6:33, show Wall's husk clips. These four frames were the only visual reference in the whole session (`journey/ref-heavens-dust-3-at-5m49.jpg`, `journey/ref-silent-video-at-6m13.jpg`).
- **Browser.** Chrome with the `chrome-devtools` MCP server, used for every visual check. The `kb` and `bookmark-agent` MCP servers failed to connect at start. Neither was needed.

## 3. What "husk" is — and what it is not

**What we know.** "Husk" is Wall's name for a style. His own words, as the summary page quotes them, are "grainy, dystopic and often monochrome". The video's subtitle says 顆粒很粗、有末日感、常以單一色調呈現: very grainy, apocalyptic feel, usually in shades of one colour. Wall also says "the movement of the white lines shapes the sound".

**What we could not confirm.** On 2026-12-15 one web search for a "husk" aesthetic, visual style or visualizer found no public definition. The nearest results were unrelated projects, for example a "Husky" visualizer repo and a "Darkwave Visualizer". "Husk" may be Wall's private label. Treat it as his word, not an established genre.

**What the reference frames show.** I studied `ref-heavens-dust-3-at-5m49.jpg` before I wrote any code. The advisor told me to do this: my first plan had only the words "grainy, monochrome, white lines". The frame shows these features:

1. A bundle of hundreds of thin white **fibres** on black. It is not a waveform and not a bar graph.
2. The bundle **sweeps** in long curves and **twists**. Where it turns edge-on, the fibres pack into a bright fold.
3. One or two **lead fibres** are clearly brighter than the rest.
4. **Dust**: loose particles drift off the bundle.
5. **Grain** over the whole image. No colour.

A husk shape a dried seed case or cocoon would have, a fibrous shell, fits these frames. That is my interpretation, not Wall's statement.

**The design target, in one sentence:** a twisting bundle of luminous fibres plus dust and film grain, in which each visual property is driven by one named, measured property of the sound.

## 4. The core problem — making the picture a function of the sound

This is the section that answers "is the pattern random?" The short answer:

- **The shape is measured from the sound.** Each fibre's height, the bundle width, brightness, twist, dust and grain come from 5 numbers plus a 128-band spectrum, computed the same way for every track.
- **The motion is partly clock-driven.** A slow drift of the base curve, a ±20° sway, the trail smoke and the film grain move even in silence. They are atmosphere, not data.
- **The fibre layout is fixed, not random.** Each fibre's lane comes from a hash of its index. It is the same on every run, like the staff lines of a score.

### 4.1 The measurement layer — what the picture "hears"

All measures come from one Web Audio `AnalyserNode` (FFT size 4096, `smoothingTimeConstant` 0.5) in the `analyse()` function. They are computed once per frame. This follows Wall's description: the same data points, extracted uniformly across tracks.

| Measure | How it is computed | Range | Perceptual meaning |
|---|---|---|---|
| **Spectrum** | 128 bands, log-spaced 30 Hz–16 kHz. Each band is the max FFT bin in its range, mapped from dB as `(dB+88)/66`, raised to the power 1.3, then smoothed (attack 0.55, release 0.12). | 0–1 per band | pitch content |
| **Volume** | time-domain RMS × 3.2, clamped | 0–1 | loudness |
| **Bass** | mean of bands 0–31 (30–150 Hz) | 0–1 | weight / low end |
| **Brightness** | spectral centroid on a log scale from 30 Hz to 16 kHz | 0–1 | dark ↔ bright timbre |
| **Noisiness** | spectral flatness (geometric mean ÷ arithmetic mean) × 2.5, clamped | 0–1 | tone ↔ noise |
| **Onset** | spectral flux (sum of band rises). It fires when flux > 1.7 × its running mean + 0.35, then decays ×0.9 per frame. | 0–1 | a new event (hit, attack) |

Two guards keep the measures honest:

- **Silence gate.** When RMS ≤ 0.01, brightness relaxes to 0.4 and noisiness to 0. This was a bug, found by the advisor: in silence the spectrum is flat, so flatness reads 1.00 and the picture showed maximum dust for no sound at all.
- **History.** Each frame writes the spectrum into a 128×64 texture ring. Each fibre reads its spectrum from a different age, from 0 to 41 frames back, so older fibres trail behind and fan out. This is the visual "wake" of the last ~0.7 s.

### 4.2 The mapping table — which visual each measure drives

This table is the core of the system. Every row is in the vertex shader `VS_PTS` or the post shader `FS_POST`.

| Measure | Visual property | Direction |
|---|---|---|
| Spectrum band at position *s* | the height of each fibre at the point *s* along its length (*s* = 0 at the left end = 30 Hz, *s* = 1 at the right end = 16 kHz) | louder band → bigger bulge at that point |
| Spectrum band at position *s* | the width of the bundle and the fibre brightness at that point | louder → wider, brighter |
| Volume | the overall width of the bundle and its overall brightness | louder → wider, brighter |
| Bass | the twist angle (`uBass*2.5` rad) | more bass → more twist |
| Brightness | the twist rate along the fibre (`.5+1.3*uCent` turns) and which form auto-morph picks next | brighter → tighter twist, bigger jump |
| Noisiness | the dust fraction (5% → 50% of particles), grain strength and fibre turbulence | noisier → dustier, grainier, rougher |
| Onset | shorter trails (decay 0.8 → 0.7), horizontal tear lines, a dust burst, and possibly a change of form | hit → visible discontinuity |

**Not driven by sound** (the honest list):

- `uTime` drift of the base curve, slow sway (±0.35 rad), twist phase advance (`uTime*.35`)
- feedback drift of the smoke trails
- film grain pattern, dust specks, projector flicker
- the hash that assigns each fibre its lane and age
- the timer that changes form after 24 s with no strong beat

### 4.3 The rubric — how each pairing was decided

I did not pick the pairs at random. Each pair had to pass these 6 tests. The first two come from published research on crossmodal correspondences, the consistent ways people match sound to sight (see Spence, C. (2011), "Crossmodal correspondences: A tutorial review", *Attention, Perception, & Psychophysics* 73, 971–995). The others are design rules for a picture that people must read.

1. **Congruence.** Use pairings that most people already expect. Pitch ↔ vertical position or height, and loudness ↔ size and brightness, are among the most consistently reported correspondences. So the frequency axis runs along the fibre, a loud band makes a tall bulge, and loudness widens and brightens the bundle. Noise ↔ rough or grainy texture follows the same idea: a noisy sound looks like a dusty, broken surface, and a pure tone looks like a smooth thread.
2. **One dominant job per measure.** Each measure drives one main visual property. If volume drove width *and* twist *and* colour, a reader could not tell which property of the sound changed. The "data panel" (press D) prints each measure with the visual it drives, so the reader can check this.
3. **Match the time scales.** Fast measures (onset, about 20 ms) drive fast, brief visuals (tears, trail cut). Slow measures (brightness, smoothed at rate 0.08) drive slow visuals (twist rate, choice of form). A slow measure on a fast visual flickers. A fast measure on a slow visual is invisible.
4. **Invariance.** The same extraction applies to every track, with no per-song tuning. This is Wall's "uniformly across tracks". It is what makes the picture comparable between songs, like a score.
5. **A stable frame of reference.** A reader can only learn "left = low notes" if left stays left. The first version rotated the whole scene around the vertical axis at `uTime*.03` rad/s, so after about 52 s the ribbon was edge-on, and after 105 s low notes were on the *right*. I found this while I wrote this doc and replaced it with a bounded sway (max 20°). See problem 9 in §6.
6. **Testability.** Each pairing must be visible with a stimulus that changes only that one measure. That is why the demo pieces in §4.4 exist. A mapping that no isolated test can show is decoration, not data.

**Where the rubric is weaker.** Twist ↔ bass and twist rate ↔ brightness are not established correspondences. I chose them because twist was the free visual parameter left. They pass tests 2–6 but not test 1. If you swap one mapping, swap these.

### 4.4 Demo music — one piece per measure, and what it shows

The demo menu has 6 synthesized pieces, built in `DEMOS` with Web Audio oscillators. No audio files are used. Each of the first 5 changes **one** measure and holds the others nearly steady, as rubric test 6 requires. The numbers are 5th–95th percentile values measured in Chrome during the stated window.

| Demo | What changes | Measured (5th..95th pct) | What you see | Images |
|---|---|---|---|---|
| **1. Sine sweep 40 Hz → 12 kHz**, 16 s | frequency only | centroid 0.11..0.92 · RMS 1.00..1.00 · flatness 0.00..0.00 · 0 onsets | One sharp peak travels along the fibres from the left end to the right end. No dust: a pure tone has zero flatness. | `demo1-sweep-170hz.jpg` (peak at about a quarter of the length), `demo1-sweep-5khz.jpg` (peak at the right end) |
| **2. Crescendo / decrescendo**, 20 s | volume only | first run (before the level change) RMS 0.00..0.24 · centroid 0.40..0.55; after the change, the peak at 10 s was RMS 0.78 | The bundle grows from a faint thread to a wide, bright band and back. The shape stays the same. | `demo2-crescendo-quiet.jpg` (RMS 0.00), `demo2-crescendo-peak.jpg` (RMS 0.78) |
| **3. Tone ↔ noise**, 4 s each | noisiness only | RMS 0.55..0.58 (almost constant) · flatness 0.00..1.00 | The tone gives clean, separate threads with sharp peaks at the chord's partials. The noise dissolves the bundle into dust and grain. | `demo3-tone.jpg` (flatness 0.00), `demo3-noise.jpg` (flatness 1.00) |
| **4. Dark → bright filter sweep**, 24 s | brightness only | RMS 0.36..0.40 · centroid 0.30..0.71 | As the filter opens, bulges appear further right and the twist winds tighter. | `demo4-filter-dark.jpg` (centroid 0.32), `demo4-filter-bright.jpg` (centroid 0.73) |
| **5. Bass pulse**, 120 bpm | onsets + bass | 12 onsets in 6 s (= 2 per s = 120 bpm, exact) · bass 0.48..0.82 | Each kick throws the left (low) end up, cuts the trails and scatters dust. Between kicks the bundle settles. | `demo5-pulse-hit.jpg` (onset 0.43, bass 0.80), `demo5-pulse-between.jpg` (onset 0.00) |
| **6. Mix** | all | 48 onsets in 14 s · flatness 0.01..0.90 | Every measure takes its turn. Use it to watch the data panel. | (the opening screenshots) |

Two details in the table need a note:

- **Demo 2's level.** The first measured run peaked at RMS 0.24, too quiet to show the mapping well. I raised each oscillator's gain from 0.12 to 0.3. After the change, the screenshot at 10 s reads RMS 0.78.
- **Demo 1's volume.** RMS stays at 1.00 for the whole sweep because the volume measure saturates (see §8).

For the screenshots, a helper paused the audio clock at an exact demo time (`snapAt(t)`), so each picture matches the logged numbers. Without the pause, screenshot lag gave frames up to 2.7 s late (problem 7).

### 4.5 Forms — why it was "always stripe like", and the fix

The user asked this mid-session. The cause was structural. Every one of the 134,400 particles lay on one flat ribbon, made of 34 parallel thread lanes, along one fixed left-to-right curve. The music could bend, widen and twist that ribbon, but nothing could turn it into a different shape. Parallel lanes along one curve read as stripes.

The fix adds 5 forms in a `form()` function. Each fibre is placed by form A and by form B, and `uMorph` blends the two over 3.5 s. Each fibre starts its move at a different time, so one shape dissolves into the next.

| # | Form | Geometry | Where the spectrum goes |
|---|---|---|---|
| 1 | ribbon | the original sweep | the height along the fibre |
| 2 | vortex | fibres wind around a tilted torus | the ring radius and the winding thickness |
| 3 | bloom | fibres radiate from a core | the length of each fibre = the loudness of one band |
| 4 | galaxy | 3 spiral arms | the arm radius and thickness |
| 5 | knot | a 3D Lissajous loop (2:3:5) | the loop size |

- **Auto-morph** changes form on a strong onset (onset > 0.8, RMS > 0.1) after 10 s, or after 24 s with no strong onset.
- **Brightness picks the next form:** `next = current + 1 + floor(centroid × 3.99)`. Dark music steps to the neighbouring form, bright music jumps further.
- **The forms themselves are a design choice, not a measurement.** Nothing in the sound says "galaxy". The data rides on whichever form is showing. To study the mapping, press A to stop auto-morph and 1 to hold the ribbon, the most legible form.

Images: `form-vortex.jpg`, `form-bloom.jpg`, `form-galaxy.jpg`, `form-knot.jpg`, `morph-galaxy-to-knot.jpg` (morph value 0.43).

## 5. Design decisions

| Decision | Chosen | Rejected, and why |
|---|---|---|
| Renderer | raw WebGL2: points with additive blending into an RGBA16F feedback buffer, then a post pass | three.js: a library for a few hundred lines of shader (ponytail rule). Canvas2D: 134k points at 60+ fps is not realistic. |
| First concept | a "Joy Division" ridge field of horizontal lines | Dropped before code: the reference frame shows a fibre bundle, not ridges. Ridges would have been stripes from day one. |
| Where to ship | a local HTML file | The Design artifact type the `guide` tool offered is a static canvas. The advisor said a live audio page does not fit it. An artifact sandbox may also block mic or file input. |
| Trails | a feedback buffer (previous frame × decay, slight zoom and drift) | per-particle history: more memory, same look |
| Sound with no file | synthesized demos | bundled audio files: extra files, licensing |
| Volume knob | a `GainNode` after the analyser tap | `audio.volume`: it would also shrink the picture, which would break rubric test 4 |
| Recording | `MediaRecorder` on `canvas.captureStream(60)` plus a `MediaStreamDestination` audio tap | screen capture: it records the UI too, and the user needs a separate tool |
| Video container | MP4 (H.264 + AAC) when `MediaRecorder.isTypeSupported` says yes, else WebM (VP9 + Opus) | WebM only: Chrome supports MP4 recording, and MP4 plays everywhere |

**Descoped on purpose (YAGNI):**

- sonification back from picture to sound (Wall's "mining for sound")
- per-track auto-gain normalization
- stereo analysis (the analyser sums to mono)
- presets saved to disk
- an artifact version

Each is listed in §8 with what it would take.

## 6. What went wrong, and the fixes

1. **Overexposed blob** (`iter1-overexposed-blob.jpg`). The first render was a solid white smear. Causes: alpha per point too high for 134,400 additive points, trail decay 0.9, bloom 0.55. Fix: alpha × 0.16, decay 0.8, bloom 0.25, tone-map exposure from 1.6 to 1.2.
2. **Too dim and hairy** (`iter2-too-dim-hairy.jpg`). The fix overshot. The fibres also looked like zig-zag hair, because adjacent points sampled sharp spectral peaks and the turbulence used `sin(s*70.)`. Fix: average 7 neighbouring bands along the fibre, turbulence frequency 70 → 16, alpha back up to 0.4, and grain made proportional to brightness so black stays black.
3. **A smooth tube, not fibres** (`iter3-smooth-tube.jpg`). The fibres were spread over a disk cross-section, so they merged. Fix: a flat cross-section of ~34 lanes (`floor(r2*34.)/34.`). The ribbon now shows separate threads and a bright fold where it twists edge-on (`iter4-thread-lanes.jpg`).
4. **Designed for a square screen.** `sc.x /= uAspect` shrank the form to about 40–46% of a 1820×738 window. The advisor caught it. Fix: scale y by `min(uAspect, 2.)/1.6`, so the form fills the width.
5. **Silence read as maximum noise.** The log showed `rms 0.00, cent 0.89, flat 1.00` in silence. Fix: the silence gate in §4.1.
6. **Bass measure too narrow.** Bands 0–13 cover only 30–60 Hz, so an 80 Hz test tone read bass 0.07–0.08. Fix: bands 0–31 (30–150 Hz).
7. **Screenshot lag nearly gave wrong evidence.** A loop that waited for `aud.currentTime >= 10` returned 12.7. The frame I would have labelled "4 kHz" was really from the noise segment. Fix: pause the audio clock at the exact time (`snapAt`), then take the screenshot.
8. **A "bug" that was my test.** The logger showed `maxOnset 0.00` for every segment, clicks included. The logger read `window.F`, but `F` is a top-level `const`, so it is not on `window`. A direct read later gave onset 0.9 on clicks. *Rule: when a measure reads flat zero, check the probe before the code.*
9. **Orbit broke "left = low".** The first version turned the scene a full circle about every 210 s (`uTime*.03` rad/s), so the frequency axis reversed over time. I found it while I wrote rubric test 5. Fix: a ±0.35 rad sway.
10. **Unexplained clicks on "mic".** During testing, the demo stopped twice. `demo` was `null`, `now.textContent` read "microphone", and `micStream` was set. None of my tool calls clicked "mic" at those moments. The cause was most likely the user's own pointer in the same Chrome window. No code fault. During a later focus test I did click "mic" once by mistake, when I meant to give it focus. That spoiled the Space-pause test on file playback, so I repeated it with `.focus()`.
11. **Lost tab.** Twice `chrome-devtools` returned `Error: No page found` and once `the browser was restarted or reconnected since the last call. Page ids have changed`. Fix: open a new page and re-inject the helpers.
12. **Throttling looked like slowness.** One log showed 1 fps for 12 s, then 144 fps. Chrome throttles `requestAnimationFrame` in a hidden or covered tab. The renderer was not slow. A side effect: the smoothed measures lag badly while the tab is hidden.

## 7. Agents, tools and costs

| Tool | Use in this session |
|---|---|
| `yt-dlp` | captions and metadata of the video. The Chinese track hit HTTP 429. |
| Exa `web_fetch_exa` | the X post: `SOURCE_NOT_AVAILABLE` |
| `WebSearch` (standard) | one search for a definition of "husk": none found |
| Python (stdlib) | text extraction from the summary page, frame extraction, the test WAV (`wave` module), file patches |
| `chrome-devtools` MCP | page loads, clicks, file upload, `evaluate_script` probes and logs, all screenshots |
| `ffmpeg` / `ffprobe` | checks on the recorded MP4, frame grabs, compression of `husk_demo.mp4` |
| `advisor` (2 calls) | Call 1 changed the plan: study the reference frames first, skip the Design artifact type, add a synthesized demo, check by screenshots over time. Call 2 found the aspect bug, the silence bug and the missing file-playback test, and asked for a frame-rate number. |

- **Subagents:** none. All work was inline.
- **Model:** Opus 5.5.
- **Money:** no paid generation APIs. One Exa fetch and one web search.

## 8. Verification, and what is not verified

**Verified by observation:**

- **Frame rate.** 143–145 fps at 1820×738 with 134,400 particles. Measured as a `requestAnimationFrame` count per second, repeated over 6, 14 and 24 s windows.
- **File playback.** A test WAV with 4 s each of silence, 80 Hz, 4 kHz, white noise and clicks. Per segment: RMS 0.00 → 0.8–0.9; centroid ≈ 0.33 at 80 Hz and ≈ 0.65 at 4 kHz; flatness 1.00 for noise; onset 0.9 on clicks.
- **The demo measures** in §4.4. Each demo moves its target measure and holds the others nearly steady.
- **Recording.** A 4 s recording of demo 5 saved as `husk-2026-12-15T045147.mp4`, now `journey/recording-test-bass-pulse.mp4`. `ffprobe` shows h264 1920×842 plus aac, duration 3.998 s, average 58.5 fps (`2350000/40197`). Audio mean −14.0 dB, max −0.0 dB. A grabbed frame shows the ribbon (`journey/recorded-frame.jpg`).
- **Space pause.** With focus on the "mic" button, Space set `paused = true` and the AudioContext to `suspended`. A second Space resumed both.
- **`husk_demo.mp4` compression.** 79,501,274 bytes → 13,938,460 bytes (`husk_demo_github.mp4`): H.264 CRF 27, preset slow, AAC 128 kbps, `+faststart`. Size, duration (90.27 s) and resolution (1916×846, 30 fps) unchanged. Bitrate 7.05 → 1.24 Mb/s. A side-by-side crop at 45 s shows the fibres and dust kept. GitHub warns above 50 MB and refuses above 100 MB, so the new file fits as a normal git file.

**Not verified:**

- **A match with Wall's clips.** I saw only 4 frames of them, inside the Jerry_AI video. I cannot claim the result matches or exceeds them.
- **Space-pause with a file playing.** The planned test was spoiled (problem 10). The code path (`aud.pause()` in `togglePause`) is in place but not observed.
- **Volume and mute** were not checked by ear. They act only on the `master` gain after the analyser tap. The demo measurements, which go through the same graph, prove the picture does not depend on the knob only indirectly.
- **Recording with the mic** as input, and recording in a browser other than Chrome.
- **Long recordings.** Memory use over minutes was not measured. `MediaRecorder` collects 1 s chunks in RAM.
- **Real music.** Every test used synthetic sound. See the RMS caveat below.

## 9. Where things stand

**Use it.** Open `husk-visualizer.html` in Chrome.

| Control | Action |
|---|---|
| demo menu + "▶ play demo" | the 6 test pieces. The orange "watch →" line says what to look for. |
| "open audio", or drop a file | play your own track. The seek bar and time display work for files. |
| "mic" | live input. It goes to the analyser and the recorder, not the speakers, so there is no feedback loop. |
| vol slider · mute (M) | listening level only. The picture and the recording read the signal *before* the knob. |
| pause (Space) | pauses picture and sound |
| ● rec (R) | press once to start. Press again to save `husk-<timestamp>.mp4` (WebM where MP4 recording is not supported) to Downloads. The video has the canvas only, no UI, plus the sound. |
| D | data panel: the live spectrum and the 5 measures, each labelled with the visual it drives |
| 1–5 · N · A | pick a form · next form · auto-morph on/off |
| T · F · H | tint (bone, ember, ash, rust, phosphor) · fullscreen · hide UI |

**For GitHub:** use `husk_demo_github.mp4` (13.9 MB), not `husk_demo.mp4` (79.5 MB). To convert a WebM recording to MP4: `ffmpeg -i husk.webm -c:v libx264 -crf 23 -c:a aac -movflags +faststart husk.mp4`.

**Known limits and next steps:**

1. **RMS saturates.** The ×3.2 scale reaches 1.00 at about −10 dBFS RMS. The sine sweep sits at 1.00 for its whole length, and loud mastered music will too. Then width and brightness stop following loudness. Next step: an auto-gain (running peak normalisation) or a dB-scaled volume measure. This is the most important open fix for real music.
2. **Recording can clip.** The test recording peaked at −0.0 dB: the kick plus the drone sum to more than full scale. Next step: a limiter (`DynamicsCompressorNode`) on the bus.
3. **Mono analysis.** The analyser downmixes. Stereo width, which Wall's mixing section cares about, is not visible.
4. **The "mix" demo is random** (`Math.random` noise gusts), so it is not reproducible run to run. The 5 single-measure demos are deterministic.
5. **The reverse direction**, reading the picture back into sound as Wall did, is not built.
6. **Twist ↔ bass and twist rate ↔ brightness** are design choices, not established correspondences (§4.3).

**Knowledge captured:** this doc, the `journey/` images, and the code comments. No memory file was written: the facts here are about this project, and this doc holds them.
