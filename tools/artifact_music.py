"""Cut the 5 public-domain Musopen recordings (Wikimedia Commons) into the artifact's MP3s.

Usage: python -I tools/artifact_music.py <download_dir> <out_dir>
<download_dir> holds src1..src5 as downloaded from Commons (see SRC). Each excerpt gets a
plain gain to -18 LUFS (no compressor, so crescendos stay intact), capped so the true peak
stays at or below -1 dBTP, then a fade-out where the excerpt ends before the piece does.
"""
import json, subprocess, sys
from pathlib import Path

# (source file, output name, start s, end s or None = whole piece, fade-out s)
# End points sit on phrase dips found in a 2 s RMS profile (Chopin 114 s, Bach 104 s, Hebrides 120 s).
SRC = [
    ('src1.ogg',  'chopin-nocturne-op9-no2.mp3',     0, 115, 4),
    ('src3.ogg',  'bach-italian-concerto-presto.mp3', 0, 104, 3),
    ('src2.flac', 'grieg-mountain-king.mp3',          0, None, 0),
    ('src4.flac', 'mendelssohn-hebrides.mp3',         0, 120, 6),
    ('src5.ogg',  'offenbach-can-can.mp3',            0, None, 0),
]
TARGET, PEAK = -18.0, -1.0

def run(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-y', *args], capture_output=True, text=True, check=True).stderr

def main(src_dir, out_dir):
    src_dir, out_dir = Path(src_dir), Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    for src, name, t0, t1, fade in SRC:
        cut = ['-ss', str(t0)] + (['-to', str(t1)] if t1 else []) + ['-i', str(src_dir / src)]
        err = run(cut + ['-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
        m = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
        gain = min(TARGET - float(m['input_i']), PEAK - float(m['input_tp']))
        af = f'volume={gain:.2f}dB'
        if fade and t1: af += f',afade=t=out:st={t1 - t0 - fade}:d={fade}'
        run(cut + ['-af', af, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-q:a', '2', str(out_dir / name)])
        print(f'{name}: input {m["input_i"]} LUFS, peak {m["input_tp"]} dBTP, gain {gain:+.2f} dB')

if __name__ == '__main__':
    main(*sys.argv[1:3])
