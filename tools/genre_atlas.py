"""Build genre-atlas.html from music/genres/features.json (made by husk_features.py).

Question it answers: do the 2 tracks of one genre drive the picture the same way?
Test: for each track, find its nearest other track in the 6 husk measures + spectrum shape.
If the nearest track is its genre twin more often than chance (1/51), the genre leaves a
measurable fingerprint in the picture. Usage: python tools/genre_atlas.py
"""
import json
import numpy as np

F = json.load(open('music/genres/features.json'))
T = json.load(open('music/genres/tracks.json'))
names = sorted(F)
genre = {n: T[n]['genre'] for n in names}
G = sorted(set(genre.values()))

def vec(f):
    s = np.array(f['spectrum']); s16 = s.reshape(16, 8).mean(1)
    return np.r_[f['rms'][1], f['rms'][2] - f['rms'][0], f['bass'][1], f['cent'][1], f['flat'][1],
                 f['onsets_per_min'] / 100, s16 / max(s16.sum(), 1e-9) * 4]

X = np.array([vec(F[n]) for n in names])
Z = (X - X.mean(0)) / (X.std(0) + 1e-9)
Z[:, 6:] *= np.sqrt(6 / 16)  # spectrum (16 dims) weighs the same in total as the 6 scalar measures
D = np.linalg.norm(Z[:, None] - Z[None], axis=2); np.fill_diagonal(D, np.inf)
nn = D.argmin(1)
hit = [genre[names[i]] == genre[names[j]] for i, j in enumerate(nn)]
rank = [int((D[i] < D[i][[k for k in range(len(names)) if k != i and genre[names[k]] == genre[names[i]]][0]]).sum()) + 1
        for i in range(len(names))]
acc = sum(hit) / len(hit)
assert len(names) == 2 * len(G), 'expected 2 tracks per genre'

def bar(v, col):
    return f'<span class="bar"><i style="width:{min(100, v * 100):.0f}%;background:{col}"></i></span>{v:.2f}'

def spark(s):
    s = np.array(s); pts = ' '.join(f'{i * 120 / 127:.1f},{30 - v * 28:.1f}' for i, v in enumerate(s))
    return f'<svg width="120" height="30"><polyline points="{pts}" fill="none" stroke="#2dd4bf" stroke-width="1.2"/></svg>'

rows = []
for g in G:
    a, b = [n for n in names if genre[n] == g]
    for n in (a, b):
        f = F[n]; i = names.index(n)
        rows.append(f'<tr class="{"first" if n == a else ""}"><td>{g if n == a else ""}</td><td>{n}</td>'
                    f'<td>{bar(f["rms"][1], "#fb923c")}</td><td>{bar(f["rms"][2] - f["rms"][0], "#fb923c")}</td>'
                    f'<td>{bar(f["bass"][1], "#f472b6")}</td><td>{bar(f["cent"][1], "#facc15")}</td>'
                    f'<td>{bar(f["flat"][1], "#94a3b8")}</td><td>{f["onsets_per_min"]:.0f}</td><td>{spark(f["spectrum"])}</td>'
                    f'<td class="{"ok" if hit[i] else "no"}">{names[nn[i]]}</td><td>{rank[i]}</td></tr>')

# genre-level summary: which measure separates genres best (between-genre / within-genre variance)
lab = ['volume', 'dynamic range', 'bass', 'brightness', 'noisiness', 'onsets/min']
sep = []
for k in range(6):
    gm = {g: X[[i for i, n in enumerate(names) if genre[n] == g], k] for g in G}
    within = np.mean([v.var() for v in gm.values()]); between = np.var([v.mean() for v in gm.values()])
    sep.append((between / (within + 1e-9), lab[k]))
sep.sort(reverse=True)

# genre means on the two axes that separate genres best in this set: rhythm density and noisiness
gm = {g: [np.mean([F[n][k] if k == 'onsets_per_min' else F[n][k][1] for n in names if genre[n] == g]) for k in ('onsets_per_min', 'flat', 'bass')] for g in G}
dots = ''.join(f'<circle cx="{60 + o / 250 * 640:.0f}" cy="{340 - fl * 300:.0f}" r="{4 + b * 10:.1f}" fill="#fb923c" fill-opacity=".55"/>'
               f'<text x="{66 + o / 250 * 640 + b * 10:.0f}" y="{344 - fl * 300:.0f}">{g}</text>' for g, (o, fl, b) in gm.items())
scatter = (f'<svg viewBox="0 0 740 380" width="100%" style="max-width:820px"><style>text{{fill:#cbd5e1;font-size:11px}}</style>'
           f'<line x1="60" y1="340" x2="720" y2="340" stroke="#334155"/><line x1="60" y1="30" x2="60" y2="340" stroke="#334155"/>'
           + ''.join(f'<text x="{60 + v / 250 * 640:.0f}" y="356" text-anchor="middle">{v}</text>' for v in range(0, 251, 50))
           + ''.join(f'<text x="52" y="{344 - v * 300:.0f}" text-anchor="end">{v:.1f}</text>' for v in (0, .5, 1))
           + '<text x="390" y="374" text-anchor="middle">onsets per minute → how often the picture tears and cuts its trails</text>'
           + '<text x="14" y="190" transform="rotate(-90 14 190)" text-anchor="middle">noisiness → dust and grain</text>' + dots + '</svg>')

html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="color-scheme" content="dark">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Husk genre atlas</title><style>
body{{background:#0f172a;color:#e2e8f0;font:14px/1.55 system-ui,sans-serif;margin:0;padding:32px;max-width:1280px}}
h1{{font-size:24px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 8px;color:#fb923c}} p,li{{color:#cbd5e1;max-width:860px}}
.card{{background:#1e293b;border:1px solid #334155;border-radius:10px;padding:16px 20px;margin:16px 0}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}} th,td{{padding:4px 8px;text-align:left;border-bottom:1px solid #1e293b;white-space:nowrap}}
th{{color:#94a3b8;font-weight:600;position:sticky;top:0;background:#0f172a}} tr.first td{{border-top:1px solid #334155}}
.bar{{display:inline-block;width:60px;height:7px;background:#334155;border-radius:4px;margin-right:6px;vertical-align:middle}}
.bar i{{display:block;height:100%;border-radius:4px}} .ok{{color:#2dd4bf}} .no{{color:#94a3b8}} .big{{font-size:30px;color:#2dd4bf;font-weight:700}}
a{{color:#2dd4bf}} code{{color:#fb923c}}</style></head><body>
<h1>Husk genre atlas</h1>
<p>{len(G)} genres, 2 instrumental tracks each ({len(names)} tracks, 45 s, ElevenLabs <code>music_v2</code>, loudness-normalised to −18 LUFS).
Every number is what the <a href="husk-visualizer.html">visualizer</a> itself measures, computed offline by
<code>tools/husk_features.py</code>, a port of the page's analysis that matches the browser to within 0.01 on each percentile.</p>
<div class="card"><h2 style="margin-top:0">Does a genre leave a fingerprint in the picture?</h2>
<p>Test: for each track, find the most similar other track by the 6 measures that drive the picture plus the average spectrum shape
(each measure scaled to equal weight). If the most similar track is the other track of the same genre, the genre is recognisable from the picture's inputs.</p>
<p><span class="big">{sum(hit)} / {len(hit)}</span> tracks ({acc:.0%}) have their genre twin as nearest neighbour. Chance is 1 in {len(names) - 1} ({1 / (len(names) - 1):.0%}).
Median rank of the twin among the {len(names) - 1} other tracks: {int(np.median(rank))}.</p>
<p>Measures that separate genres best (variance between genre means ÷ variance inside a genre; higher = more genre-typical):
{", ".join(f"<b>{l}</b> {v:.1f}" for v, l in sep)}.</p>
<p><b>Caveats.</b> 2 tracks per genre is a small sample. Both tracks of a genre come from prompts written for this study, and a prompt names instruments and tempo,
so twins share a description as well as a genre. The tracks are AI-generated, not recordings. Loudness normalisation removes the
level differences that real masters have (a metal master is louder than a folk master), so <i>volume</i> is under-weighted here.</p></div>
<h2>Patterns that hold across genres</h2>
<div class="card">{scatter}
<p>Each dot is a genre (mean of its 2 tracks). Dot size = bass level, which drives the twist.</p>
<ul>
<li><b>Rhythm density sorts genres into calm and busy pictures.</b> Ambient (7 onsets/min), Indian classical (39) and film score (51) give few tears; the picture flows. Punk (234), funk (230), afrobeat (222), salsa (219) and the dance genres (180–200) tear and re-cut the trails 3–4 times a second.</li>
<li><b>Electronic bass music and distorted guitars fill the picture with dust.</b> Noisiness median: drum and bass 0.99, dubstep 0.99, disco 0.91, punk 0.86, house 0.83, metal 0.82. Ambient is 0.05, film score and lo-fi 0.15. Acoustic folk is a surprise at 0.74: dense strummed steel strings are noise-like to this measure.</li>
<li><b>Bass separates "heavy" from "light".</b> Bass median is 0.55–0.61 for metal, dubstep, drum and bass, hip hop, afrobeat, punk and house (large twist angle); it is 0.12–0.15 for ambient and Indian classical (small twist angle).</li>
<li><b>Compressed genres hold a constant width.</b> Volume range (95th−5th percentile) is lowest for metal 0.19, punk 0.22 and drum and bass 0.26: the bundle stays the same width. Reggae and film score reach 0.56: the bundle breathes.</li>
<li><b>Brightness is consistent inside a genre but has a narrow range.</b> It has the highest between/within ratio (3.25), but most genres sit between 0.60 and 0.79; only ambient (0.48), lo-fi (0.49) and film score (0.52) are clearly darker. On screen, most genres sit on the pale half of the colour ramp (u = 0.55 to 0.89); ambient, lo-fi and film score are clearly more ember (u = 0.33 to 0.40).</li>
</ul>
<p><b>What does not hold:</b> genres that share a groove family share a picture. Disco sits next to 70s disco-pop, metal next to punk, funk next to afrobeat, folk next to Christmas. So the picture shows a <i>family</i> (calm acoustic, dense dance, distorted heavy), not a named genre. Only drum and bass, dubstep and Indian classical had both tracks as each other's nearest neighbour; their sound is narrow and specific.</p></div>
<h2>All tracks</h2>
<p>Columns are medians over the 45 s. <i>Dynamic range</i> = 95th − 5th percentile of volume. <i>Spectrum</i> = average of the 128 bands,
left = 30 Hz, right = 16 kHz: this is the shape the fibres take on average. <i>Nearest</i> is green when it is the genre twin.
<i>Twin rank</i> = position of the twin in the similarity list (1 = nearest).</p>
<table><tr><th>genre</th><th>track</th><th>volume → width</th><th>dynamic range</th><th>bass → twist</th><th>brightness → colour</th>
<th>noisiness → dust</th><th>onsets/min → tears</th><th>spectrum (fibre shape)</th><th>nearest track</th><th>twin rank</th></tr>
{"".join(rows)}</table>
<p style="margin-top:24px">Prompts: <code>music/genres/tracks.json</code>. Measures: <code>music/genres/features.json</code>.
Rebuild: <code>python tools/husk_features.py music/genres/features.json music/genres/*.mp3 &amp;&amp; python tools/genre_atlas.py</code>.</p>
</body></html>'''
open('genre-atlas.html', 'w', encoding='utf-8').write(html)
print(f'nearest-neighbour twin hits {sum(hit)}/{len(hit)} = {acc:.0%}; chance {1 / (len(names) - 1):.1%}; median twin rank {np.median(rank)}')
print('separation:', ', '.join(f'{l} {v:.2f}' for v, l in sep))
