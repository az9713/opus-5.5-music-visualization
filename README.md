# GPT-6.3 Astra music visualization — "husk"

A live, in-browser music visualizer in the grainy, monochrome "husk" style that composer Michael Wall describes in his GPT-6.3 Astra field report. Every shape on screen is driven by a named, measured property of the sound. A data panel shows the numbers as they drive the picture.

[![Demo video: click to play](journey/video-thumbnail.jpg)](https://az9713.github.io/gpt-6.3-astra-music-visualization/husk_demo_github.mp4)

*Click the picture to play the demo video (90 s, 13.9 MB, with sound).*

## Live pages

| Page | What it is |
|---|---|
| [**HUSK visualizer**](https://az9713.github.io/gpt-6.3-astra-music-visualization/husk-visualizer.html) | The visualizer. Pick a demo piece, open an audio file, or use the mic. Press D for the data panel and R to record a video. |
| [**A composer's "second pair of ears"**](https://az9713.github.io/gpt-6.3-astra-music-visualization/astra-musician-second-ears-jerry-ai.html) | A summary of both sources, with each claim checked against OpenAI's documentation and independent tests |

The visualizer is one HTML file with no libraries (WebGL2 + Web Audio). It runs in Chrome. Other browsers are untested.

## Sources

1. **The X post:** Michael Wall (@sound4movement), ["gpt-6.3 astra for professional musicians"](https://x.com/sound4movement/status/2131466762399162531), X Article, 2026-12-11. Wall is a dance composer and an early tester of GPT-6.3 Astra. In use 4 of his post he describes "husk" visuals that are driven by frequency, volume and timbre.
2. **The video:** Jerry_AI 工具X實作X新知, ["音樂家怎麼跟GPT-6.3 Astra合作？讓 AI 聽了 500 多首作品兩遍｜怎麼把 AI 當成自己的第二雙耳朵"](https://www.youtube.com/watch?v=LNds7iGLQz4), YouTube, 2026-12-12, 11:11. It is a Mandarin retelling of Wall's post and reuses his clips.

This project is not affiliated with Michael Wall, Jerry_AI or OpenAI. The visualizer is an independent build in the style the post describes, not Wall's software.

## How the sound drives the picture

Each frame, the page measures the sound in the same way for every track:

| Measure | Visual it drives |
|---|---|
| Spectrum: 128 log bands, 30 Hz–16 kHz | The height of each fibre along its length. The left end is low notes, the right end is high notes. |
| Volume (RMS) | The width and brightness of the fibre bundle |
| Bass, 30–150 Hz | The twist angle |
| Brightness (spectral centroid) | The twist rate, and which shape comes next |
| Noisiness (spectral flatness) | Dust, grain and turbulence |
| Onset (spectral flux jump) | Shorter trails, tear lines, a dust burst, and possibly a shape change |

Each of the five single-measure demo pieces changes only one measure, so you can see which visual it drives. Some motion does not come from the sound: a slow drift, a sway of up to 20°, the smoke trails and the grain. [DEVELOPMENT-JOURNEY.md](DEVELOPMENT-JOURNEY.md) gives these details:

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
| T · F · H | Tint · fullscreen · hide the controls |

To convert a WebM recording to MP4:

```
ffmpeg -i husk.webm -c:v libx264 -crf 23 -c:a aac -movflags +faststart husk.mp4
```

## Known limits

- **Loud tracks:** the volume measure reaches its maximum (1.00) at about −10 dBFS RMS. With loud mastered music, width and brightness then stop following loudness.
- **Clipping:** recordings can clip on loud kicks, because there is no limiter yet.
- **Mono:** the analysis sums the channels to mono, so stereo width does not show.
