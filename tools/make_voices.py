#!/usr/bin/env python3
"""Offline dubbing: renders every spoken line of the episode with espeak-ng (Italian) into public/audio/<scene>/<n>.mp3.
One distinct voice per character; mood changes speed/pitch. Usage: python3 tools/make_voices.py lines.json
Requires espeak-ng and ffmpeg. Lines JSON is produced by tools/dump-lines.cjs (needs `npm run dev` on :5199)."""
import json, subprocess, sys, os, tempfile
# char -> (espeak variant, pitch 0-99, speed wpm, ffmpeg filter)
V = {
  'valdrek': ('m7', 18, 118, 'lowpass=f=3800,aecho=0.8:0.6:70|140:0.35|0.2,volume=1.2'),
  'sira': ('f2', 58, 150, 'highpass=f=120'), 'dorian': ('m3', 32, 135, 'lowpass=f=4200'),
  'aldric': ('m2', 28, 140, 'lowpass=f=4500'), 'tobias': ('m1', 92, 170, 'highpass=f=200'),
  'vesna': ('f3', 44, 138, 'highpass=f=140'), 'brann': ('m7', 22, 130, 'lowpass=f=4000'),
  'maelis': ('f2', 66, 152, 'highpass=f=130'), 'ruth': ('f4', 52, 128, 'highpass=f=130,lowpass=f=5000'),
  'cassian': ('m1', 50, 160, ''), 'nico': ('m1', 66, 172, 'highpass=f=140'),
  'ines': ('f2', 72, 168, 'highpass=f=150'), 'lume': ('f1', 60, 148, 'highpass=f=130,lowpass=f=3400,aecho=0.7:0.5:30:0.3'),
  'dax': ('m4', 36, 140, ''), 'hui': ('m6', 26, 112, 'lowpass=f=4200'),
}
MOOD = {'sad': (-8, -14), 'angry': (6, 14), 'tense': (3, 6), 'cold': (-4, -6), 'warm': (4, -4), 'wry': (5, 6), 'calm': (0, 0)}
def main(path):
    d = json.load(open(path)); out = {}
    root = os.path.join(os.path.dirname(__file__), '..', 'public', 'audio'); os.makedirs(root, exist_ok=True)
    for sid, lines in d.items():
        os.makedirs(os.path.join(root, sid), exist_ok=True); out[sid] = []
        for i, l in enumerate(lines):
            var, pitch, spd, flt = V.get(l['char'], ('m1', 45, 150, ''))
            dp, ds = MOOD.get(l.get('mood', 'calm'), (0, 0))
            wav = tempfile.mktemp(suffix='.wav')
            subprocess.run(['espeak-ng', '-v', 'it+' + var, '-p', str(max(0, min(99, pitch + dp))), '-s', str(spd + ds), '-g', '4', '-w', wav, l['text']], check=True)
            mp3 = os.path.join(root, sid, f'{i}.mp3')
            af = ','.join(x for x in ['silenceremove=start_periods=1:start_threshold=-50dB', 'areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse', 'highpass=f=70', flt, 'loudnorm=I=-17:TP=-2:LRA=7'] if x)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', af, '-ar', '24000', '-ac', '1', '-b:a', '48k', mp3], check=True)
            dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3]).decode())
            out[sid].append({'t0': l['t0'], 'file': f'audio/{sid}/{i}.mp3', 'dur': round(dur, 3)}); os.remove(wav)
    json.dump(out, open(os.path.join(root, 'manifest.json'), 'w'), indent=1); print('lines:', sum(len(v) for v in out.values()))
main(sys.argv[1])
