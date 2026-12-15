"""Generate the ElevenLabs demo tracks for the husk visualizer. Key comes from ../.env, never printed."""
import json, sys, time
from pathlib import Path
from elevenlabs import ElevenLabs

ROOT = Path(sys.argv[1])
key = next(l.split('=', 1)[1].strip().strip('"\'') for l in (ROOT / '.env').read_text().splitlines()
           if l.lower().startswith('elevenlabs_api_key='))
client = ElevenLabs(api_key=key)
out = ROOT / 'music'; out.mkdir(exist_ok=True)

TRACKS = {
    'ambient-swell': "Slow cinematic ambient piece in D minor, about 60 bpm. It starts almost silent with one sustained low synth drone, then warm strings and a soft wordless pad swell to a loud, wide climax around the middle, then fade back to near silence. Instrumental, no vocals, no drums.",
    'techno-pulse': "Dark minimal techno at 128 bpm. Deep punchy four-on-the-floor kick drum, rolling sub bass, crisp off-beat hi-hats, sparse metallic percussion. Hypnotic, steady, driving. Instrumental, no vocals.",
    'piano-wander': "Solo grand piano, sparse and lyrical, about 72 bpm. A single melody that wanders from the low register up to very high notes and back down, with clear single notes and a few gentle chords. Close and dry, little reverb. Instrumental.",
    'industrial-dust': "Dystopian industrial soundscape. Distorted metallic clanks, hissing white-noise bursts, grinding machine textures over a low drone, occasional heavy hits. Gritty, harsh, lo-fi, bleak. Instrumental, no vocals.",
    'dark-to-dawn': "Orchestral piece that moves from dark to bright. It begins with low cellos and double basses, muffled and dark, then gradually adds violas, violins, flutes and glockenspiel, and ends on a brilliant, high, shimmering major chord. Instrumental, no vocals.",
}
only = sys.argv[2:] or list(TRACKS)
meta = json.loads((out / 'tracks.json').read_text()) if (out / 'tracks.json').exists() else {}
for name in only:
    t = time.time()
    audio = client.music.compose(prompt=TRACKS[name], music_length_ms=45000, model_id='music_v2',
                                 output_format='mp3_44100_128')
    f = out / f'{name}.mp3'
    with open(f, 'wb') as fh:
        for chunk in audio:
            fh.write(chunk)
    meta[name] = {'prompt': TRACKS[name], 'model_id': 'music_v2', 'music_length_ms': 45000}
    print(f'{name}: {f.stat().st_size} bytes in {time.time()-t:.0f}s', flush=True)
(out / 'tracks.json').write_text(json.dumps(meta, indent=2))
