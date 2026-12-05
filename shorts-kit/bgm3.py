#!/usr/bin/env python3
"""ショート用 BGM を 3 種類、その場で合成する(外部素材なし・権利フリー・乱数固定)。
小節の頭を台本の山場(問い→答えの始まり 7.8 秒、エントリー 16.8 秒)にそろえる。

  python3 bgm3.py <動画.mp4> <台本.json> <出力フォルダ>
    → 出力フォルダ/<名前>_A_lofi.mp4 / _B_trap.mp4 / _C_pop.mp4 と各 .wav
映像はそのままコピーし、元の効果音の下に BGM を敷いて -14 LUFS・true peak -1 dBTP に合わせる。

A lofi : 80bpm。くぐもった鍵盤とゆるいドラム。落ち着いて図を読ませる
B trap : 80bpm(ハイハットは 16 分・3 連)。808 の低音。冒頭の「負ける」緊張を引っ張る
C pop  : 133bpm。4 つ打ちと明るい和音。テンポで最後まで運ぶ
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
hz = lambda m: 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def lp(x, fc):
    """FFT で低域だけ残す(静的)。"""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def hp(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4), len(x))


def sweep_lp(x, fc_of_t, blk=4096):
    """時間で変わる低域通過(重ね合わせのブロック処理)。fc_of_t(秒)→Hz。"""
    out = np.zeros(len(x) + blk)
    win = np.hanning(blk)
    f = np.fft.rfftfreq(blk, 1 / SR)
    for i in range(0, len(x), blk // 2):
        seg = np.zeros(blk)
        s = x[i:i + blk]
        seg[:len(s)] = s
        fc = fc_of_t((i + blk / 2) / SR)
        out[i:i + blk] += np.fft.irfft(np.fft.rfft(seg * win) / np.sqrt(1 + (f / fc) ** 4), blk)
    return out[:len(x)]


def verb(x, t60=1.2, seed=5):
    r = np.random.default_rng(seed)
    n = int(t60 * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / t60)
    ir = lp(ir, 6000)
    m = len(x) + n
    size = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
    return y / (np.max(np.abs(y)) or 1) * (np.max(np.abs(x)) or 1)


class Track:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)

    def add(self, t, x, pan=0.0, vol=1.0):
        i = int(t * SR)
        if i >= self.n or i < 0:
            return
        x = x[:self.n - i] * vol
        self.L[i:i + len(x)] += x * np.sqrt((1 - pan) / 2)
        self.R[i:i + len(x)] += x * np.sqrt((1 + pan) / 2)


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def env_adsr(n_sec, a, d, s, r, hold):
    t = tt(n_sec)
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s))
    return e * np.where(t > hold, np.exp(-(t - hold) / r), 1)


# ---- 楽器 ----
def keys(m, dur, bright=1.0, seed=0, decay=1.4):
    """エレピ風(FM の軽いベル + 減衰)。decay を小さくすると長く伸びる。"""
    t = tt(dur + 0.6)
    f = hz(m)
    mod = np.sin(2 * np.pi * f * 2 * t) * 1.2 * bright * np.exp(-t * 3)
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * decay)
    x *= np.minimum(1, t / 0.005) * np.where(t > dur, np.exp(-(t - dur) * 10), 1)
    return x


def pad(ms, dur, detune=0.12, bright=2500):
    t = tt(dur + 0.8)
    x = np.zeros_like(t)
    for m in ms:
        for d in (-detune, 0, detune):
            ph = 2 * np.pi * hz(m + d) * t
            x += (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.3       # のこぎり波
    x = lp(x, bright)
    e = np.minimum(1, t / 0.4) * np.where(t > dur, np.exp(-(t - dur) * 5), 1)
    return x * e / len(ms)


def kick(punch=1.0, dur=0.35):
    t = tt(dur)
    f = 48 + 110 * punch * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare(r, dur=0.22, tone=190):
    t = tt(dur)
    n = hp(r.standard_normal(len(t)), 1500) * np.exp(-t * 22)
    b = np.sin(2 * np.pi * tone * t) * np.exp(-t * 30)
    return 0.7 * n + 0.5 * b


def clap(r, dur=0.25):
    t = tt(dur)
    e = sum(np.exp(-np.maximum(0, t - k * 0.011) * 60) * (t >= k * 0.011) for k in range(3))
    e += np.exp(-t * 14) * 0.5
    return hp(r.standard_normal(len(t)), 900) * e * 0.6


def hat(r, dur=0.05, open_=False):
    t = tt(0.25 if open_ else dur)
    return hp(r.standard_normal(len(t)), 7000) * np.exp(-t * (12 if open_ else 80))


def sub808(m, dur, glide_from=None):
    t = tt(dur)
    f = hz(m) * np.ones_like(t)
    if glide_from is not None:
        f = hz(m) + (hz(glide_from) - hz(m)) * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(2.2 * x) / np.tanh(2.2)                          # スマホでも聞こえる倍音
    return x * np.minimum(1, t / 0.004) * np.exp(-t * 1.1) * np.where(t > dur - 0.05, np.maximum(0, (dur - t) / 0.05), 1)


def pluck(m, dur=0.25):
    t = tt(dur)
    ph = 2 * np.pi * hz(m) * t
    x = (2 * ((ph / (2 * np.pi)) % 1) - 1)
    return lp(x, 3500) * np.exp(-t * 14)


def riser(r, dur):
    t = tt(dur)
    x = r.standard_normal(len(t))
    x = sweep_lp(x, lambda s: 300 + 9000 * (s / dur) ** 2)
    return x * (t / dur) ** 2


def crackle(r, dur):
    n = int(dur * SR)
    x = np.zeros(n)
    idx = r.integers(0, n, int(dur * 25))
    x[idx] = r.uniform(-1, 1, len(idx))
    return hp(x, 1500) * 0.5 + lp(r.standard_normal(n), 400) * 0.02


# ---- 3 曲 ----
# 山場(台本 v15 の秒): Q=問い「どうする？」, S=答えの始まり, E=エントリー, D=模式図, END=最後のカード
def song_A(dur, M):
    """lofi 80bpm(1 小節 3.0 秒)。小節の頭を S=7.8・E=16.8 に置く。"""
    r = np.random.default_rng(1)
    bar = 3.0
    beat = bar / 4
    tr = Track(dur)
    off = M["S"] % bar                                           # 7.8 → 1.8
    chords = [[62, 65, 69, 72, 76], [55, 59, 62, 65, 69], [60, 64, 67, 71, 74], [57, 60, 64, 67, 71]]   # Dm9 G13 Cmaj9 Am9
    bass = [38, 43, 36, 45]
    t0 = off - bar                                               # 頭から鳴らす(弱起)
    k = 0
    while t0 < dur:
        ch, b = chords[k % 4], bass[k % 4]
        full = t0 >= M["S"] - 0.01
        diag = M["D"] <= t0 < M["END"]
        for j, m in enumerate(ch):                               # 少しずらして弾く(手弾き感)
            # 和音は小節の終わりまで伸ばす(1.4 だと小節の後半がほぼ無音になった。2026-12-05 v16 の critic「無音の間」)
            tr.add(t0 + j * 0.018, keys(m, bar * 0.97, 0.6, decay=0.6), pan=(j - 2) * 0.2, vol=0.16)
        if full:
            tr.add(t0, keys(b, bar * 0.8, 0.3), vol=0.45)
            for q in range(4):
                tb = t0 + q * beat
                sw = beat / 2 * 1.16                             # はねる 8 分
                if not diag or q in (0, 2):
                    if q in (0, 2):
                        tr.add(tb, kick(0.8), vol=0.55)
                        if q == 2:
                            tr.add(tb + sw, kick(0.6), vol=0.3)
                    else:
                        tr.add(tb, snare(r), vol=0.32)
                tr.add(tb, hat(r), pan=0.3, vol=0.10)
                tr.add(tb + sw, hat(r), pan=0.3, vol=0.07)
        t0 += bar
        k += 1
    L, R = tr.L, tr.R
    cr = crackle(r, dur)
    L, R = L + cr * 0.05, R + cr * 0.05
    # 問いまでは電話越しのようにこもらせ、S で開く
    fc = lambda s: 900 if s < M["Q"] else (900 + 4100 * min(1, (s - M["Q"]) / (M["S"] - M["Q"])) ** 2)
    L, R = sweep_lp(L, fc), sweep_lp(R, fc)
    return L, R


def song_B(dur, M):
    """trap 80bpm(ハーフタイム)。冒頭は 808 とパッドだけ、Q でハイハット、E で全部。"""
    r = np.random.default_rng(2)
    bar = 3.0
    beat = bar / 4
    tr = Track(dur)
    off = M["S"] % bar
    prog = [([57, 60, 64], 33), ([53, 57, 60], 29), ([52, 56, 59], 28), ([57, 60, 64], 33)]   # Am F E Am
    lead = [76, 72, 71, 69]
    t0 = off - bar
    k = 0
    while t0 < dur:
        ch, b = prog[k % 4]
        tr.add(t0, pad(ch, bar, bright=1800 if t0 < M["E"] else 3200), vol=0.30)
        diag = M["D"] <= t0 < M["END"]
        # 808(Q までは 1 小節に 1 発)
        if t0 < M["S"] - 0.01:
            tr.add(t0, sub808(b, bar * 0.95), vol=0.55)
        else:
            tr.add(t0, sub808(b, beat * 1.4), vol=0.6)
            tr.add(t0 + beat * 1.5, sub808(b, beat * 1.0), vol=0.5)
            tr.add(t0 + beat * 2.75, sub808(b, beat * 1.2, glide_from=b + 7 if k % 2 else None), vol=0.5)
        if t0 >= M["S"] - 0.01:
            tr.add(t0, kick(1.0), vol=0.5)
            if not diag:
                tr.add(t0 + beat * 2, clap(r), vol=0.55)        # ハーフタイムの 3 拍目
            n16 = 16
            for q in range(n16):
                th = t0 + q * beat / 4
                if q in (12, 13, 14, 15) and k % 2 == 1 and not diag:   # 2 小節ごとに 3 連のロール
                    for z in range(3):
                        tr.add(th + z * beat / 12, hat(r, 0.03), pan=-0.25, vol=0.10)
                elif q % 2 == 0 or t0 >= M["E"] - 0.01:
                    tr.add(th, hat(r), pan=-0.25, vol=0.10 if q % 4 == 0 else 0.07)
        if t0 >= M["E"] - 0.01 and not diag:                     # エントリーから上の音(覚えやすい 4 音)
            for q, m in enumerate(lead):
                tr.add(t0 + q * beat, pluck(m, beat * 0.9), pan=0.3, vol=0.16)
        t0 += bar
        k += 1
    rs = riser(r, 1.5)
    tr.add(M["E"] - 1.5, rs, vol=0.10)
    L, R = tr.L, tr.R
    wl, wr = verb(L, 1.4, 3), verb(R, 1.4, 4)
    return L * 0.85 + wl * 0.2, R * 0.85 + wr * 0.2


def song_C(dur, M):
    """pop 133bpm(1 小節 1.8 秒)。S と E が小節の頭。Q→S で盛り上げ、D で落ち着く。"""
    r = np.random.default_rng(3)
    bar = 1.8
    beat = bar / 4
    tr = Track(dur)
    off = M["S"] % bar
    chords = [[65, 69, 72, 76], [67, 71, 74, 77], [64, 67, 71, 74], [69, 72, 76, 79]]   # Fmaj7 G7 Em7 Am7
    bass = [41, 43, 40, 45]
    t0 = off - bar * 2
    k = 0
    side = np.ones(int(dur * SR) + SR)                             # キックで和音を一瞬下げる(ポンプ)
    while t0 < dur:
        ch, b = chords[k % 4], bass[k % 4]
        on = t0 >= M["S"] - 0.01
        diag = M["D"] <= t0 < M["END"]
        for q in range(4):                                       # 和音は 8 分の裏で刻む
            for h in (0, 1):
                ts = t0 + q * beat + h * beat / 2
                if h == 1 or not on:
                    for j, m in enumerate(ch):
                        tr.add(ts, pluck(m, beat * 0.45), pan=(j - 1.5) * 0.25, vol=0.07)
        if on:
            for q in range(4):
                tb = t0 + q * beat
                tr.add(tb, kick(1.1, 0.3), vol=0.55 if not diag else 0.35)
                i = int(tb * SR)
                if 0 <= i < len(side):
                    e = 1 - 0.6 * np.exp(-tt(beat) / 0.08)
                    side[i:i + len(e)] = np.minimum(side[i:i + len(e)], e[:len(side) - i])
                tr.add(tb + beat / 2, hat(r, open_=True), pan=0.3, vol=0.06)
                if q in (1, 3) and not diag:
                    tr.add(tb, clap(r), vol=0.45)
                tr.add(tb + beat / 2, pluck(b, beat * 0.4) * 0.9 + np.sin(2 * np.pi * hz(b) * tt(beat * 0.4)) * np.exp(-tt(beat * 0.4) * 6), vol=0.40)
        else:
            if t0 + bar > M["Q"]:                                # 問いの間はスネアを詰めて上げていく
                n = 8 if t0 + bar <= M["S"] - bar else 16
                for q in range(n):
                    tr.add(t0 + q * bar / n, snare(r, 0.12, 220), vol=0.06 + 0.16 * q / n)
        if t0 >= M["E"] - 0.01 and not diag:                     # エントリーから上のメロディ
            mel = [ch[3] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 12]
            for q, m in enumerate(mel):
                tr.add(t0 + q * beat, keys(m, beat * 0.8, 1.0), pan=-0.2, vol=0.13)
        t0 += bar
        k += 1
    tr.add(M["S"] - 1.8, riser(r, 1.8), vol=0.12)
    tr.add(M["E"] - 1.8, riser(r, 1.8), vol=0.10)
    s = side[:tr.n]
    L, R = tr.L, tr.R
    return L * s, R * s


def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(out.split("I:")[-1].split("LUFS")[0])
    p = float(out.split("Peak:")[-1].split("dBFS")[0])
    return i, p


def write_wav(path, L, R):
    import wave
    x = np.stack([L, R], 1)
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def main(video, script, outdir):
    sc = json.load(open(script))
    starts, t = [], 0.0
    for s in sc["shots"]:
        starts.append(t); t += s["dur"]
    dur = t
    # 山場: 問い(2)・答え(3)・エントリー(6)・模式図(12)・カード(13)
    M = {"Q": starts[2], "S": starts[3], "E": starts[6], "D": starts[12], "END": starts[13]}
    print("marks", M)
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "_sfx.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(SR), tmp], check=True)
    import wave
    with wave.open(tmp) as w:
        sfx = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sfx = np.concatenate([sfx, np.zeros(max(0, int(dur * SR) - len(sfx)))])[:int(dur * SR)]
    base = os.path.splitext(os.path.basename(video))[0]
    fade = np.minimum(1, np.minimum(tt(dur) / 0.05, (dur - tt(dur)) / 1.2))
    # 効果音の鳴っている所(20ms の窓で -40dB 超)。下げ始め 10ms 前・戻り 0.25 秒
    w = int(0.02 * SR)
    lvl = np.sqrt(np.convolve(sfx ** 2, np.ones(w) / w, mode="same"))
    on = (lvl > 10 ** (-40 / 20)).astype(float)
    on = np.convolve(on, np.ones(int(0.25 * SR)), mode="full")[:len(on)] > 0          # 鳴り終わって 0.25 秒は下げたまま
    on = np.concatenate([on[int(0.01 * SR):], np.zeros(int(0.01 * SR), bool)]) | on   # 10ms 前から
    duck = np.where(on, 10 ** (-9 / 20), 1.0)
    k = int(0.04 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    for key, fn in (("A_lofi", song_A), ("B_trap", song_B), ("C_pop", song_C)):
        L, R = fn(dur, M)
        L, R = L[:len(sfx)] * fade, R[:len(sfx)] * fade
        # BGM の大きさ: 曲だけで効果音より 10dB 小さい RMS。さらに効果音が鳴る間は 9dB 下げる(効果音を埋めない)
        rms_m = np.sqrt(np.mean((L ** 2 + R ** 2) / 2)) or 1
        rms_s = np.sqrt(np.mean(sfx[np.abs(sfx) > 0.01] ** 2))
        g = rms_s * 10 ** (-10 / 20) / rms_m * duck
        mixL, mixR = sfx + L * g, sfx + R * g
        pk = max(np.max(np.abs(mixL)), np.max(np.abs(mixR)))
        raw = os.path.join(outdir, f"{base}_{key}.raw.wav")
        write_wav(raw, mixL / pk * 0.5, mixR / pk * 0.5)
        wav = os.path.join(outdir, f"{base}_{key}.wav")
        music = os.path.join(outdir, f"{base}_{key}.bgm_only.wav")
        write_wav(music, L / (np.max(np.abs(L)) or 1) * 0.8, R / (np.max(np.abs(R)) or 1) * 0.8)
        # -14 LUFS / true peak -1 dBTP に 2 パスで合わせる
        out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af",
                              "loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        js = json.loads(out[out.rfind("{"):out.rfind("}") + 1])
        af = (f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
              f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", str(SR), wav], check=True)
        mp4 = os.path.join(outdir, f"{base}_{key}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", mp4], check=True)
        os.remove(raw)
        i, pk = lufs(mp4)
        if pk > -1.0:                                            # AAC にしたあとのピークが -1 dBTP を超えたら、その分だけ下げて入れ直す
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", f"volume={-1.2 - pk:.2f}dB", wav + ".tmp.wav"], check=True)
            os.replace(wav + ".tmp.wav", wav)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", mp4], check=True)
        print(key, "LUFS/peak", lufs(mp4))
    os.remove(tmp)


if __name__ == "__main__":
    main(*sys.argv[1:4])
