# Music visualization — "husk"

A live, in-browser music visualizer in the grainy, monochrome "husk" style that composer Michael Wall describes in his GPT-6.3 Astra field report. Every shape on screen is driven by a named, measured property of the sound. A data panel shows the numbers as they drive the picture. The project includes 57 instrumental tracks made for it (26 genres), a genre study, and a full mathematical treatment of the sound-to-picture map.

[![Demo video: click to play](journey/video-thumbnail.jpg)](https://az9713.github.io/opus-5.5-music-visualization/husk_demo_github.mp4)

*Click the picture to play demo 1 (90 s, 13.9 MB, with sound).*

[![Demo video 2: click to play](journey/video2-thumbnail.jpg)](https://az9713.github.io/opus-5.5-music-visualization/demo2_github.mp4)

*Click the picture to play demo 2 (69 s, 13.4 MB, with sound). It shows the vortex form with the data panel open.*

## The mathematics: how the sound becomes the picture

**Live page: [husk-math.html](https://az9713.github.io/opus-5.5-music-visualization/husk-math.html)**

The math page (rendered with MathJax) derives every step from the audio samples to the pixels, and checks each formula against a measurement:

- **Frequency axis.** A tone of frequency *f* lands at band *b*(*f*) = 128 · ln(*f*/30) / ln(16000/30), so each octave is 14.1 bands and "left = low" is a log-frequency scale. A4 (440 Hz) sits at *s* = 0.428 along each fibre.
- **The five measures,** with their exact formulas: volume (RMS), bass (mean of bands 0–31), brightness (log spectral centroid), noisiness (spectral flatness; white noise gives √2 · e<sup>−γ/2</sup> / √(π/2) ≈ 0.846 before scaling), and onsets (spectral flux against an adaptive threshold).
- **Time constants** of every smoother, τ = −Δ*t* / ln(1 − α): from 21 ms (a band's attack) to 200 ms (brightness).
- **Geometry:** the ribbon equation, the viewer camera (orbit and zoom; the frequency order is guaranteed for orbits up to 27°), the twist angle θ = 2π*s* · 1.384 + 0.35*t* + 2.5*B* (the number of turns is fixed; brightness drives colour), and a proof that the frequency axis never reverses under the sway.
- **Light:** additive points, trail gain 1/(1 − *d*) = 5, tone map, dust probability.
- **Colour (new):** by default, brightness *C* sets the tint on a straight line from ember E = (1, 0.45, 0.15) to ash A = (0.80, 0.90, 1.00): *u* = clamp((*C* − 0.30)/0.55, 0, 1), τ = E + *u*(A − E). A proof shows that a brighter sound never gives a darker tint (luminance rises by a factor of 2.27, CIELAB *L*\* from 64.6 to 90.0), and that the colour can be read back as brightness. The page cites the listening studies behind the choice and says which part of it is a design choice.
- **A decomposition theorem:** the picture is a fixed function of the last 0.68 s of measured sound, the clock, and a fixed hash layout. There is no randomness and no per-track tuning.
- **Statistics of the genre atlas,** and a list of known faults (for example, trail brightness still depends on the screen refresh rate; trail length no longer does).

The browser and the offline port (`tools/husk_features.py`) agree to within 0.011 on every percentile of every measure.

## Live pages

| Page | What it is |
|---|---|
| [**HUSK visualizer**](https://az9713.github.io/opus-5.5-music-visualization/husk-visualizer.html) | The visualizer. Pick a demo piece, open an audio file, or use the mic. Press D for the data panel and R to record a video. To see the colour mapping, play "dark → bright filter sweep": the tint moves from ember to ash and back. Press T to choose a fixed tint. Drag to orbit, scroll to zoom, double-click to reset. |
| [**The mathematics**](https://az9713.github.io/opus-5.5-music-visualization/husk-math.html) | Derivations, proofs and measured checks of the whole sound-to-picture map. |
| [**Genre atlas**](https://az9713.github.io/opus-5.5-music-visualization/genre-atlas.html) | 26 genres, 52 tracks: what each genre does to the picture, and whether a genre is recognisable. |
| [**A composer's "second pair of ears"**](https://az9713.github.io/opus-5.5-music-visualization/astra-musician-second-ears-jerry-ai.html) | A summary of both sources, with each claim checked against OpenAI's documentation and independent tests |

The visualizer is one HTML file with no libraries (WebGL2 + Web Audio). It runs in Chrome. Other browsers are untested.

## Claude artifact copy (free to copy)

[`artifact/`](artifact/) is a copy of the visualizer for a Claude artifact: [husk — music visualizer](https://claude.ai/artifact/BhiamnHYuQqNqbKX84NCu4). Anyone can "Make a copy" of an artifact, so it holds only material that is free to copy:

- **Music:** 5 public-domain recordings from [Musopen](https://musopen.org/) on Wikimedia Commons. The recording licence of each file was checked on its Commons page (CC0 or released to the public domain by Musopen, not only "the composition is old").

  | Track | Length | Recording licence |
  |---|---|---|
  | [Grieg, *In the Hall of the Mountain King*](https://commons.wikimedia.org/wiki/File:Grieg_-_Peer_Gynt_Suite_No._1,_Op._46_-_IV._In_the_Hall_of_the_Mountain_King_(Musopen_Symphony).flac), Musopen Symphony | 2:34 | PD-author (Musopen) |
  | [Offenbach, Can-Can](https://commons.wikimedia.org/wiki/File:Offenbach_-_Orpheus_in_the_Underworld_-_Overture,_Can_Can_section.ogg), Musopen | 1:47 | Public-domain dedication |
  | [Chopin, Nocturne Op. 9 No. 2](https://commons.wikimedia.org/wiki/File:Chopin_Nocturne_No._2_in_E_Flat_Major,_Op._9.ogg), Peter Johnston | 1:55 (excerpt) | CC0 |
  | [Bach, Italian Concerto, Presto](https://commons.wikimedia.org/wiki/File:J._S._Bach_-_Italian_Concerto,_BWV._971_-_3._Presto.ogg), Radek Materka | 1:44 (excerpt) | CC0 |
  | [Mendelssohn, *Hebrides Overture*](https://commons.wikimedia.org/wiki/File:Mendelssohn_-_Hebrides_Overture,_Op._26_(Musopen_Symphony).flac), Musopen Symphony | 2:00 (opening) | PD-author (Musopen) |

  `tools/artifact_music.py` cuts them: a plain gain to −18 LUFS (no compressor, so crescendos stay), true peak at most −1 dBTP, a fade-out on excerpts. *Hebrides* ends at −21.6 LUFS because of the peak cap.
- **No ElevenLabs tracks.** The ElevenLabs Music Terms forbid making the output available for third parties to use or download as a music library. The 57 tracks stay on this site for listening only; the artifact links here.
- **Removed:** microphone, recording and drag-drop (the artifact frame blocks them) and the 6 synthetic test signals. "Open your own track" still works.
- **Layout:** the bottom-left holds only the controls and a status line, so the picture stays clear. One card at a time on the right: **Make it your own** (open at load on screens 900 px and wider) or the **data** panel. The card tells a reader how to copy the artifact and offers 4 change ideas; a tap copies one to paste into Chat. The notice, credits and key list sit in the card.
- **Touch screens:** the key list is hidden, a tap shows the controls, and the "data" and "make it yours" buttons open the right-hand card.

## Sources

1. **The X post:** Michael Wall (@sound4movement), ["gpt-6.3 astra for professional musicians"](https://x.com/sound4movement/status/2131466762399162531), X Article, 2026-12-11. Wall is a dance composer and an early tester of GPT-6.3 Astra. In use 4 of his post he describes "husk" visuals that are driven by frequency, volume and timbre.
2. **The video:** Jerry_AI 工具X實作X新知, ["音樂家怎麼跟GPT-6.3 Astra合作？讓 AI 聽了 500 多首作品兩遍｜怎麼把 AI 當成自己的第二雙耳朵"](https://www.youtube.com/watch?v=LNds7iGLQz4), YouTube, 2026-12-12, 11:11. It is a Mandarin retelling of Wall's post and reuses his clips.

This project is not affiliated with Michael Wall, Jerry_AI or OpenAI. The visualizer is an independent build in the style the post describes, not Wall's software.

## The music collection: 57 tracks

All music in this project is instrumental, 45 s per track, made with the ElevenLabs Music API (`music_v2`) and set to the same loudness (−18 LUFS). The visualizer menu lists all of it in 3 groups:

| Group | Tracks | Purpose |
|---|---|---|
| Music: showcase | 5 | Each track stresses one measure (table below). Folder `music/`. |
| Genres | 52 (26 genres × 2) | The genre study. Folder `music/genres/`. |
| Test sounds | 6 | Synthesized in the page. Each changes only one measure. |

The prompts are in `music/tracks.json` and `music/genres/tracks.json`; the generator scripts are `tools/gen_music.py` and `tools/gen_genres.py` (they read the line `elevenlabs_API_KEY=...` from a local `.env`, which is not committed).

### Showcase tracks

The 5 showcase tracks, 45 s each, are written to stress one measure each, so you can hear real music and see which visual it drives.

| Track | Written to stress | Measured (5th / median / 95th percentile) |
|---|---|---|
| ambient swell | volume over a whole piece | volume 0.00 / 0.44 / 0.54; 9 onsets/min |
| techno pulse, 128 bpm | onsets and bass | 129 onsets/min; bass 0.44 / 0.60 / 0.68 |
| piano wander | frequency position | noisiness 0.01 / 0.02 / 0.16 (clean threads) |
| industrial dust | noisiness | noisiness 0.11 / 0.72 / 1.00 |
| dark to dawn (orchestra) | brightness | brightness 0.40 / 0.59 / 0.66 |

Numbers come from `tools/husk_features.py` (file `music/features.json`).

## Genre atlas: is there a pattern per genre?

**Live page: [genre-atlas.html](https://az9713.github.io/opus-5.5-music-visualization/genre-atlas.html)**

26 genres, 2 ElevenLabs tracks each (52 tracks): classical, baroque, film score, 70s pop, 70s folk, disco, funk, jazz, blues, country/bluegrass, bossa nova, salsa, afrobeat, reggae, Celtic, Indian classical, Christmas, metal, punk, synthwave, house, drum and bass, dubstep, hip hop, lo-fi, ambient. Each track is also in the visualizer menu. `tools/husk_features.py` computes the same measures as the page, offline (it matches the browser to within 0.01 on each percentile), and `tools/genre_atlas.py` builds the page.

Result in short: the picture shows a genre **family**, not a named genre. For 8 of 52 tracks (15%; chance is 2%) the most similar track is the other track of the same genre. Rhythm density (7 onsets/min for ambient, 234 for punk), noisiness (0.05 ambient, 0.99 drum and bass) and bass (0.12 Indian classical, 0.61 dubstep) sort genres into calm acoustic, dense dance and distorted heavy pictures.

## How the sound drives the picture

Each frame, the page measures the sound in the same way for every track:

| Measure | Visual it drives |
|---|---|
| Spectrum: 128 log bands, 30 Hz–16 kHz | The height of each fibre along its length. The left end is low notes, the right end is high notes. |
| Volume (RMS) | The width and brightness of the fibre bundle |
| Bass, 30–144 Hz | The twist angle |
| Brightness (spectral centroid) | The colour (default: dark ember for dark sounds, pale ash for bright sounds), and which shape comes next |
| Noisiness (spectral flatness) | Dust, grain and turbulence |
| Onset (spectral flux jump) | Shorter trails, tear lines, a dust burst, and possibly a shape change |

Each of the five single-measure demo pieces changes only one measure, so you can see which visual it drives. Some motion does not come from the sound: a slow drift, a sway of up to 20°, the smoke trails and the grain. [The mathematics page](https://az9713.github.io/opus-5.5-music-visualization/husk-math.html) gives the exact formulas. [DEVELOPMENT-JOURNEY.md](DEVELOPMENT-JOURNEY.md) gives these details:

- the rubric for each pairing
- the measured numbers for each demo
- screenshots of each demo
- the parts of the motion that are *not* driven by the sound
- the problems and fixes along the way

## Controls

| Control | Action |
|---|---|
| Demo menu + "▶ play demo" | Play a test piece. The orange "watch →" line says what to look for. |
| "open audio", or drop a file | Play your own track, with a seek bar |
| "mic" | Live input. It does not go to the speakers, so there is no feedback loop. |
| vol slider · mute (M) | Listening level only. The picture and the recording take the sound before the volume control. |
| Space | Pause and resume |
| ● rec (R) | Press once to start. Press again to save `husk-<time>.mp4` (WebM where the browser cannot record MP4). The video has the picture without the controls, plus the sound. |
| D | Data panel: the live spectrum and the five measures |
| 1–5 · N · A | Pick a shape (ribbon, vortex, bloom, galaxy, knot) · next shape · auto-morph on/off |
| Drag · wheel (or + / −) · double-click (or O) | Orbit the camera around the husk · zoom in and out · reset to the default front view. Touch: one-finger drag orbits. The default view keeps low notes on the left; an orbit of more than 27° to either side can show them elsewhere. |
| T · F · H | Colour · fullscreen · hide the controls. The default colour follows brightness. T steps through 5 fixed tints (bone, ember, ash, rust, phosphor) and back to the default. A fixed tint carries no sound data. |

To convert a WebM recording to MP4:

```
ffmpeg -i husk.webm -c:v libx264 -crf 23 -c:a aac -movflags +faststart husk.mp4
```

## Known limits

- **Loud tracks:** the volume measure reaches its maximum (1.00) at about −10 dBFS RMS. With loud mastered music, width and brightness then stop following loudness.
- **Clipping:** recordings can clip on loud kicks, because there is no limiter yet.
- **Mono:** the analysis sums the channels to mono, so stereo width does not show.
- **Trail brightness depends on the screen refresh rate.** Trail length does not: the half-life is 52 ms at every rate (measured 51.77 ms at 144 Hz). But each frame adds its points again, so the trails are 5 times one frame's light at 60 Hz and 11.3 times at 144 Hz. The tone map limits the visible difference. Scaling each frame's light by the frame length would equalise it, but would dim each single frame on a fast screen, so no fix is chosen.
- **No loudness model:** volume is plain RMS, which weights all frequencies equally. A bass-heavy track reads louder than it sounds. A LUFS-style weighting filter would correct this.
- **Coarse low end:** the 32 bass bands share 11 FFT bins.
- **Design choices, not measured correspondences:** bass → twist angle, and the warm-to-cool hue of the tint. The twist rate (1.384 turns) is fixed and carries no sound data; it could be given a measure later.
- **Not checked:** figure 4 of the math page was not inspected by eye, and the math page was not tested on a phone.

The full list, with the formulas, is in [§10 of the math page](https://az9713.github.io/opus-5.5-music-visualization/husk-math.html#limits).
