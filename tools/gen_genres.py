"""Generate 2 instrumental tracks per genre with ElevenLabs music_v2. Key read from <root>/.env, never printed."""
import json, sys, time
from pathlib import Path
from elevenlabs import ElevenLabs
ROOT = Path(sys.argv[1])
key = next(l.split('=', 1)[1].strip().strip('"\'') for l in (ROOT / '.env').read_text().splitlines() if l.lower().startswith('elevenlabs_api_key='))
client = ElevenLabs(api_key=key)
out = ROOT / 'music' / 'genres'; out.mkdir(parents=True, exist_ok=True)
G = {
 'classical': ["Classical-era string quartet, bright allegro in a major key, two violins, viola and cello, clear melody and counterpoint, concert-hall acoustics.",
               "Romantic-era symphony orchestra, slow movement that builds: strings, woodwinds, French horns, timpani, sweeping melody, concert hall."],
 'pop-70s': ["1970s soft-rock pop instrumental: Rhodes electric piano, warm bass guitar, steady drums, acoustic guitar, lush string section, mid-tempo.",
             "1970s disco-pop instrumental: four-on-the-floor drums, octave bass line, funky rhythm guitar, string stabs, brass hits, 120 bpm."],
 'jazz': ["Small-combo swing jazz: walking upright bass, ride cymbal swing, comping piano, tenor saxophone solo, medium-up tempo, live club sound.",
          "Cool jazz ballad: brushed snare, upright bass, soft piano chords, muted trumpet melody, slow and intimate."],
 'christmas': ["Festive Christmas orchestral instrumental: sleigh bells, glockenspiel, pizzicato strings, French horns, warm and joyful, bright major key.",
               "Cozy Christmas jazz piano trio instrumental with sleigh bells: piano melody, upright bass, brushed drums, warm and gentle."],
 'metal': ["Heavy metal instrumental: heavily distorted rhythm guitars, palm-muted riffs, double-kick drums, crash cymbals, aggressive, fast.",
           "Doom metal instrumental: slow, crushing downtuned distorted guitars, heavy drums, droning bass, dark and massive."],
 'house': ["Deep house instrumental at 122 bpm: four-on-the-floor kick, off-beat open hi-hats, warm sub bass, jazzy organ chords, smooth.",
           "Big-room EDM instrumental at 128 bpm: punchy kick, sidechained supersaw chords, build-up with riser and snare roll, then a loud drop."],
 'lofi': ["Lo-fi hip hop instrumental: dusty boom-bap drums, vinyl crackle, mellow jazzy Rhodes chords, soft bass, relaxed 80 bpm.",
          "Chill lo-fi beat instrumental: muffled kick and snare, tape hiss, warm guitar loop, soft pads, slow and sleepy."],
 'reggae': ["Roots reggae instrumental: one-drop drum groove, deep round bass line, off-beat guitar skank, organ bubble, laid-back 75 bpm.",
            "Dub reggae instrumental: heavy bass, sparse drums with echo and spring reverb, off-beat chords, melodica phrases."],
 'disco': ["Classic late-1970s disco instrumental at 120 bpm: four-on-the-floor kick, open hi-hat on the off-beats, octave-jumping bass, lush violin section, funky guitar, brass.",
           "Euro-disco instrumental at 124 bpm: pulsing sequenced synth bass, steady kick, sparkling synth arpeggios, string pads, handclaps."],
 'folk-70s': ["Early-1970s American folk-pop instrumental: warm strummed 12-string acoustic guitar, gentle fingerpicking, soft upright bass, light brushes, mountain and open-road feeling, sunny and sincere.",
              "1970s singer-songwriter folk instrumental: fingerpicked acoustic guitar, harmonica melody, soft piano, light shaker, wistful and pastoral."],
 'blues': ["Slow Chicago electric blues: expressive bending lead guitar, shuffle drums, walking bass, barrelhouse piano, 12-bar form.",
           "Acoustic Delta blues: fingerpicked steel-string guitar with slide, foot stomp, harmonica phrases, raw and sparse."],
 'country': ["Upbeat country instrumental: twangy telecaster, pedal steel, fiddle, acoustic guitar strumming, train-beat drums.",
             "Bluegrass instrumental: fast banjo rolls, mandolin, fiddle, upright bass, flatpicked acoustic guitar."],
 'funk': ["1970s funk instrumental: tight syncopated drums, slap bass, scratchy wah guitar, horn section stabs, clavinet, 105 bpm.",
          "P-funk style groove instrumental: deep synth bass, clavinet riffs, layered horns, heavy one-beat emphasis."],
 'hiphop': ["Boom-bap hip hop instrumental at 90 bpm: hard swung drums, sampled soul chords, deep bass, vinyl texture.",
            "Trap instrumental at 140 bpm: booming 808 bass, rapid hi-hat rolls, sharp claps, dark bell melody."],
 'dnb': ["Liquid drum and bass instrumental at 174 bpm: fast breakbeats, rolling reese bass, lush pads, soulful keys.",
         "Neurofunk drum and bass at 174 bpm: aggressive growling bass, tight snappy breaks, dark sci-fi textures."],
 'ambient': ["Pure ambient soundscape: slowly evolving synth pads, soft shimmering textures, no drums, very calm and spacious.",
             "Ambient drone: deep sustained tones, gentle granular textures, field-recording wind, almost motionless."],
 'baroque': ["Baroque harpsichord and string ensemble: lively contrapuntal allegro, basso continuo, bright and ornamented.",
             "Baroque pipe organ fugue: interweaving voices, pedal bass, majestic cathedral reverb."],
 'bossa': ["Bossa nova instrumental: nylon-string guitar with syncopated bossa rhythm, soft brushed drums, upright bass, flute melody.",
           "Samba jazz instrumental: lively samba percussion, acoustic piano, upright bass, saxophone melody."],
 'punk': ["Fast punk rock instrumental: loud distorted power chords, driving eighth-note bass, frantic fast drums, raw garage sound.",
          "Pop-punk instrumental: bright distorted guitars, energetic snare-heavy drums, catchy guitar lead, 170 bpm."],
 'synthwave': ["1980s synthwave instrumental: gated reverb drums, arpeggiated analog synth bass, bright saw lead, neon nostalgic, 100 bpm.",
               "Darksynth instrumental: heavy distorted analog bass, pounding drums, menacing synth leads, 118 bpm."],
 'salsa': ["Salsa instrumental: piano montuno, congas, timbales, cowbell, bass tumbao, bright trumpet and trombone section.",
           "Cuban son instrumental: tres guitar, bongos, maracas, claves, upright bass, warm trumpet."],
 'afrobeat': ["1970s Afrobeat instrumental: interlocking guitars, driving polyrhythmic drums, deep bass, big horn riffs, organ.",
              "Modern Afrobeats instrumental: log drum bass, shakers, syncopated percussion, smooth guitar licks, 108 bpm."],
 'celtic': ["Celtic folk instrumental: fast jig on fiddle and tin whistle, bodhran drum, acoustic guitar, joyful.",
            "Slow Celtic air: uilleann pipes melody over soft harp and low drone, wistful."],
 'indian': ["Indian classical instrumental: sitar raga with tanpura drone, tabla entering and building speed.",
            "Indian classical bansuri flute alap over tanpura drone, slow and meditative, then gentle tabla."],
 'dubstep': ["Heavy dubstep instrumental at 140 bpm: half-time drums, massive wobble bass, metallic growls, big drop.",
             "Melodic dubstep instrumental: emotional supersaw chords, half-time drums, heavy bass drop, soaring lead."],
 'filmscore': ["Epic film-score trailer music: huge taiko drums, brass ostinato, choir-like synth pads, building to a massive hit.",
               "Gentle film-score theme: solo piano and warm strings, tender, slowly swelling, cinematic."],
}
meta_p = out / 'tracks.json'; meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
for genre, prompts in G.items():
    for i, p in enumerate(prompts, 1):
        name = f'{genre}-{i}'
        if (out / f'{name}.mp3').exists(): continue
        t = time.time()
        try:
            audio = client.music.compose(prompt=p + ' Instrumental, no vocals.', music_length_ms=45000, model_id='music_v2', output_format='mp3_44100_128')
            with open(out / f'{name}.mp3', 'wb') as fh:
                for c in audio: fh.write(c)
            meta[name] = {'genre': genre, 'prompt': p + ' Instrumental, no vocals.', 'model_id': 'music_v2', 'music_length_ms': 45000,
                          'post_processing': 'ffmpeg loudnorm I=-18 LUFS, TP=-1.5 dB, LRA=11'}
            print(f'{name}: ok {time.time()-t:.0f}s', flush=True)
        except Exception as e:
            print(f'{name}: FAILED {str(e)[:300]}', flush=True)
        meta_p.write_text(json.dumps(meta, indent=2))
