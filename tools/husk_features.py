"""Offline port of the visualizer's analyse() so any audio file can be measured without playing it.

Same numbers the picture uses: a Web Audio AnalyserNode (fftSize 4096, Blackman window,
smoothingTimeConstant 0.5) read 60 times a second, then the same bands, smoothing and onset rule
as husk-visualizer.html. Usage:  python tools/husk_features.py out.json file1.mp3 file2.mp3 ...
"""
import json, subprocess, sys
import numpy as np

SR, N, FPS, NB, LO, HI = 44100, 4096, 60, 128, 30.0, 16000.0


def decode(path):
    # Web Audio downmixes stereo as 0.5*(L+R); ffmpeg's '-ac 1' is 1.414x louder, so average here
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2).mean(1)


def features(x):
    win = np.blackman(N)  # AnalyserNode uses a Blackman window
    hz = SR / N
    edges = LO * (HI / LO) ** (np.arange(NB + 1) / NB)
    lo = np.floor(edges[:-1] / hz).astype(int)
    hi = np.maximum(lo, np.floor(edges[1:] / hz).astype(int))
    top = min(N // 2, int(HI / hz))
    k = np.arange(1, top)
    smag = np.zeros(N // 2)
    bands, prev = np.zeros(NB), np.zeros(NB)
    F = dict(rms=0., bass=0., cent=.4, flat=0., onset=0., flux=0.)
    rows, onsets = [], 0
    hop = SR // FPS
    for end in range(N, len(x), hop):
        frame = x[end - N:end]
        mag = np.abs(np.fft.rfft(frame * win))[:N // 2] / N
        smag = .5 * smag + .5 * mag                        # smoothingTimeConstant 0.5
        db = 20 * np.log10(smag + 1e-30)
        m = np.array([db[a:b + 1].max() for a, b in zip(lo, hi)])
        v = np.clip((m + 88) / 66, 0, 1) ** 1.3
        bands += (v - bands) * np.where(v > bands, .55, .12)
        rms = min(1., np.sqrt(np.mean(frame ** 2)) * 3.2)
        lin = 10 ** (db[k] / 20) + 1e-9
        cent = np.log(max(LO, (lin * k * hz).sum() / lin.sum()) / LO) / np.log(HI / LO)
        flat = np.exp(np.log(lin).mean()) / lin.mean()
        flux = np.maximum(0, bands - prev).sum(); prev = bands.copy()
        was = F['onset']
        if flux > F['flux'] * 1.7 + .35: F['onset'] = 1.
        if F['onset'] > .85 >= was: onsets += 1
        F['flux'] += (flux - F['flux']) * .06; F['onset'] *= .9
        live = rms > .01
        F['rms'] += (rms - F['rms']) * .25
        F['bass'] += (bands[:32].mean() - F['bass']) * .3
        F['cent'] += ((cent if live else .4) - F['cent']) * .08
        F['flat'] += ((min(1, flat * 2.5) if live else 0) - F['flat']) * .08
        rows.append([F['rms'], F['bass'], F['cent'], F['flat'], *bands])
    a = np.array(rows)
    sec = len(x) / SR
    pct = lambda c: [round(float(np.percentile(a[:, c], p)), 3) for p in (5, 50, 95)]
    return dict(seconds=round(sec, 1), onsets_per_min=round(onsets / sec * 60, 1),
                rms=pct(0), bass=pct(1), cent=pct(2), flat=pct(3),
                spectrum=[round(float(v), 3) for v in a[:, 4:].mean(0)])


if __name__ == '__main__':
    out = {p.replace('\\', '/').split('/')[-1].rsplit('.', 1)[0]: features(decode(p)) for p in sys.argv[2:]}
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    for n, f in out.items():
        print(f"{n:22s} rms {f['rms']} bass {f['bass']} cent {f['cent']} flat {f['flat']} onsets/min {f['onsets_per_min']}")
