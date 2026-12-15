"""Compute the figures of husk-math.html and splice them between <!--FIG:name--> markers.

Every curve is computed from the same formulas as husk-visualizer.html (via husk_features.py
for the spectra). Usage: python tools/husk_math_figs.py
"""
import re
import numpy as np
import husk_features as H

LO, HI, NB = 30.0, 16000.0, 128
AX = 'stroke="#64748b" stroke-width="1"'


def poly(pts, col, w=1.8, dash=''):
    d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}"{da}/>'


def band_map():
    # x: log frequency 20 Hz..20 kHz on 60..560; y: band index 0..128 on 230..30
    fx = lambda f: 60 + 500 * np.log(f / 20) / np.log(1000)
    by = lambda b: 230 - b / 128 * 200
    f = np.geomspace(LO, HI, 200)
    b = NB * np.log(f / LO) / np.log(HI / LO)
    out = [f'<line x1="60" y1="230" x2="560" y2="230" {AX}/>', f'<line x1="60" y1="30" x2="60" y2="230" {AX}/>']
    for t in (20, 100, 1000, 10000):
        out.append(f'<text x="{fx(t):.0f}" y="246" text-anchor="middle" font-size="12">{t if t < 1000 else str(t // 1000) + "k"}</text>')
    for t in (0, 32, 64, 96, 128):
        out.append(f'<text x="52" y="{by(t) + 4:.0f}" text-anchor="end" font-size="12">{t}</text>')
    out.append(poly(zip(fx(f), by(b)), '#2dd4bf', 2.2))
    for fr, lab, dx in ((80, 'kick 80 Hz', 8), (440, 'A4 440 Hz', 8), (4000, '4 kHz', -12)):
        bb = NB * np.log(fr / LO) / np.log(HI / LO)
        anchor = 'start' if dx > 0 else 'end'
        out.append(f'<circle cx="{fx(fr):.1f}" cy="{by(bb):.1f}" r="4" fill="#fb923c"/>'
                   f'<text x="{fx(fr) + dx:.0f}" y="{by(bb) + (18 if dx > 0 else -8):.0f}" font-size="12" text-anchor="{anchor}">{lab} → b = {bb:.1f}</text>')
    out.append(f'<rect x="60" y="{by(32):.1f}" width="{fx(150) - 60:.1f}" height="{230 - by(32):.1f}" fill="#fb923c" fill-opacity=".12"/>'
               f'<text x="{fx(150) + 6:.0f}" y="224" font-size="12">bass: bands 0–31 (30–144 Hz)</text>')
    out.append('<text x="310" y="266" text-anchor="middle" font-size="13">frequency f (Hz, log scale)</text>'
               '<text x="16" y="130" font-size="13" text-anchor="middle" transform="rotate(-90 16 130)">band index b</text>')
    return '<svg class="setupfig" viewBox="0 0 580 275" width="100%" role="img" aria-label="band index against log frequency">' + ''.join(out) + '</svg>'


def smoothers():
    # unit-step responses at 60 Hz of each exponential smoother, plus the onset envelope 0.9^n
    tx = lambda t: 60 + t * 500
    vy = lambda v: 210 - v * 180
    n = np.arange(61)
    out = [f'<line x1="60" y1="210" x2="560" y2="210" {AX}/>', f'<line x1="60" y1="30" x2="60" y2="210" {AX}/>']
    for t in (0, .25, .5, .75, 1):
        out.append(f'<text x="{tx(t):.0f}" y="226" text-anchor="middle" font-size="12">{t:g}</text>')
    for v in (0, .5, 1):
        out.append(f'<text x="52" y="{vy(v) + 4:.0f}" text-anchor="end" font-size="12">{v:g}</text>')
    rows = [(.55, '#2dd4bf', 'band attack α=0.55 (τ 21 ms)', ''), (.25, '#fb923c', 'volume α=0.25 (τ 58 ms)', ''),
            (.12, '#a78bfa', 'band release α=0.12 (τ 130 ms)', ''), (.08, '#facc15', 'brightness, noisiness α=0.08 (τ 200 ms)', '')]
    for i, (a, c, lab, d) in enumerate(rows):
        y = 1 - (1 - a) ** n
        out.append(poly(zip(tx(n / 60), vy(y)), c, 2, d))
        out.append(f'<line x1="330" y1="{128 + i * 17}" x2="352" y2="{128 + i * 17}" stroke="{c}" stroke-width="2"/>'
                   f'<text x="358" y="{132 + i * 17}" font-size="12">{lab}</text>')
    out.append(poly(zip(tx(n / 60), vy(.9 ** n)), '#e2e8f0', 1.6, '5 4'))
    out.append(f'<line x1="330" y1="196" x2="352" y2="196" stroke="#e2e8f0" stroke-width="1.6" stroke-dasharray="5 4"/>'
               f'<text x="358" y="200" font-size="12">onset envelope 0.9ⁿ (half-life 110 ms)</text>')
    out.append('<text x="310" y="244" text-anchor="middle" font-size="13">time after a step (s)</text>'
               '<text x="16" y="120" font-size="13" text-anchor="middle" transform="rotate(-90 16 120)">response</text>')
    return '<svg class="setupfig" viewBox="0 0 580 252" width="100%" role="img" aria-label="step responses of the smoothers">' + ''.join(out) + '</svg>'


def ribbon():
    # ribbon centreline y(s) and half-width w(s) at t=0 for three inputs; spectra from the offline port
    sr = 44100
    t = np.arange(sr * 2) / sr
    rng = np.random.default_rng(1)
    cases = [('silence', np.zeros_like(t), '#94a3b8'),
             ('sine 440 Hz, amplitude 0.5', .5 * np.sin(2 * np.pi * 440 * t), '#2dd4bf'),
             ('white noise, amplitude 0.25', rng.uniform(-.25, .25, t.size), '#fb923c')]
    s = np.linspace(0, 1, 400)
    sx = lambda v: 60 + v * 500
    yy = lambda v: 150 - v * 75
    out = [f'<line x1="60" y1="270" x2="560" y2="270" {AX}/>']
    for v in (0, .25, .5, .75, 1):
        out.append(f'<text x="{sx(v):.0f}" y="286" text-anchor="middle" font-size="12">{v:g}</text>')
    for i, (lab, x, c) in enumerate(cases):
        f = H.features(x)
        spec = np.array(f['spectrum'])
        rms = f['rms'][1]
        taps = np.array([np.interp(np.clip(s + k * .012, 0, 1) * NB - .5, np.arange(NB), spec) for k in range(-3, 4)])
        sp = taps.mean(0)
        base = -.62 + .95 * (3 * s**2 - 2 * s**3) + .32 * np.sin(s * 3.3) + .16 * np.sin(s * 7.1 + 1)
        y = base + (sp - .25) * .55 * (.5 + rms * 1.6)
        w = .035 + .24 * sp * (.3 + rms * 1.5) + .05 * np.sin(s * np.pi)
        up = list(zip(sx(s), yy(y + w)))
        lo = list(zip(sx(s), yy(y - w)))[::-1]
        out.append('<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in up + lo) + f'" fill="{c}" fill-opacity=".14"/>')
        out.append(poly(zip(sx(s), yy(y)), c, 2))
        out.append(f'<line x1="70" y1="{24 + i * 17}" x2="92" y2="{24 + i * 17}" stroke="{c}" stroke-width="2"/>'
                   f'<text x="98" y="{28 + i * 17}" font-size="12">{lab}: volume {rms:.2f}</text>')
        print(f'{lab}: rms {rms:.3f}, max sp {sp.max():.3f} at s={s[sp.argmax()]:.3f}, max lift {((sp - .25) * .55 * (.5 + rms * 1.6)).max():.3f}')
    b440 = NB * np.log(440 / LO) / np.log(HI / LO) / NB
    out.append(f'<line x1="{sx(b440):.1f}" y1="76" x2="{sx(b440):.1f}" y2="270" stroke="#2dd4bf" stroke-dasharray="3 4" stroke-width="1"/>'
               f'<text x="{sx(b440) + 6:.0f}" y="262" font-size="12">s = 0.428 (440 Hz)</text>')
    out.append('<text x="310" y="304" text-anchor="middle" font-size="13">position along the fibre s (0 = 30 Hz, 1 = 16 kHz)</text>')
    return '<svg class="setupfig" viewBox="0 0 580 312" width="100%" role="img" aria-label="ribbon centreline and width for three sounds">' + ''.join(out) + '</svg>'


if __name__ == '__main__':
    p = 'husk-math.html'
    html = open(p, encoding='utf-8').read()
    for name, fn in (('bandmap', band_map), ('smooth', smoothers), ('ribbon', ribbon)):
        tag = f'<!--FIG:{name}-->'
        assert html.count(tag) == 2, name
        html = re.sub(f'{re.escape(tag)}.*?{re.escape(tag)}', lambda m: tag + fn() + tag, html, flags=re.S)
    open(p, 'w', encoding='utf-8').write(html)
