"""Analyse every track in music_lib/: duration, tempo, loudness curve, biggest 'drop' moments. Writes music_lib/library.json."""
import json, glob, os, re, numpy as np, librosa

lib = []
for f in sorted(glob.glob('/home/claude/reel/music_lib/*.mp3')):
    y, sr = librosa.load(f, sr=22050, mono=True)
    dur = len(y) / sr
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
    # 1-second smoothed loudness in dB
    win = int(sr / 512)
    sm = np.convolve(rms, np.ones(win) / win, mode='same')
    db = 20 * np.log10(sm + 1e-6)
    # drop = biggest rise of loudness from the 2s before to the 2s after a point
    w2 = 2 * win
    rise = np.full_like(db, -99)
    for i in range(w2, len(db) - w2):
        rise[i] = db[i:i + w2].mean() - db[i - w2:i].mean()
    drops = []
    for i in np.argsort(rise)[::-1]:
        if rise[i] < 3: break
        if all(abs(t[i] - d) > 6 for d, _ in drops):
            drops.append((round(float(t[i]), 2), round(float(rise[i]), 1)))
        if len(drops) == 3: break
    # snap drops to nearest beat
    bt = librosa.frames_to_time(beats, sr=sr)
    drops = [(round(float(bt[np.argmin(abs(bt - d))]), 2) if len(bt) else d, r) for d, r in drops]
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    name = re.sub(r'^[0-9a-f]{8}-', '', os.path.basename(f))[:-4]
    per_s = [round(float(db[np.argmin(abs(t - s))]), 1) for s in range(int(dur))]
    lib.append(dict(file=os.path.basename(f), name=name, dur=round(dur, 1), bpm=round(tempo, 1),
                    loud_db=round(float(np.percentile(db, 90)), 1), brightness=round(cent),
                    drops=drops, energy_per_sec=per_s))
    print(f"{name[:55]:55s} {dur:6.1f}s {tempo:6.1f}bpm drops={drops}")
json.dump(lib, open('/home/claude/reel/music_lib/library.json', 'w'), indent=1)
