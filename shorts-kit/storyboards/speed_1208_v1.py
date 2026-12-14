"""fx_usdjpy_1208 v1 の仕上げ(2026-12-14 ユーザー指示「作成動画見本(=1121 v16)のように」。speed_1121_v16.py と同じ作り)。
- 映像: 模式図(カット 9)以外を 1.5 倍速。40fps で描いて 60fps で並べる。模式図は 60fps の等速。
- 声: VOICEVOX 青山龍星(speaker 13)。読むのは縦書きテロップの文言と CTA だけ(番号の①〜④は読まない)。模式図の間は読まない。
- 効果音・BGM(A lofi)・ラウドネスは v16 と同じ。

  python3 shorts-kit/storyboards/speed_1208_v1.py
"""
import io, json, os, subprocess, sys, urllib.parse, urllib.request, wave
import numpy as np

ROOT = '/home/user/-'
sys.path.insert(0, ROOT + '/shorts-kit')
import bgm3, se

SPEED, KEEP = 1.5, {9}                     # 模式図は等速
SRC = ROOT + '/shorts-kit/scripts/fx_usdjpy_1208_v1.json'
V15 = ROOT + '/output/fx_1208/base_60fps.mp4'           # 等速の 60fps(模式図に使う)
OUT = ROOT + '/output/fx_usdjpy_1208_v6.mp4'
WORK = ROOT + '/output/fx_1208/work'
SR = 48000
VV, SPK = 'http://127.0.0.1:50021', 13
# カット番号 → 読む文(テロップの文言どおり。読み違えやすい所だけかなで指定)と最低の速さ
SAY = {0: "トライアングルを、下に抜けた瞬間に、売ると…", 1: "下への抜けは、ダマシもある", 2: "待てる人は、ここが違う", 3: "高値を、更新",
       4: "短期リボンが、ななじゅうごイーエムエーを、うわぬけ", 5: "ていこうたいに、リテスト",
       6: "にひゃくエスエムエーに、切り下げライン", 7: "抜けたら、買い", 8: "こんきょが、よっつ、そろった所",
       10: "保存して、次のトレードで試す"}
BASE_SPEED, MAX_SPEED = 1.4, 1.6

os.makedirs(WORK, exist_ok=True)
sc = json.load(open(SRC))
S = sc['shots']

# ---- 1. 映像 ----
fast = json.load(open(SRC))
fast['fps'] = 40
fast['assets'] = os.path.relpath(os.path.join(os.path.dirname(SRC), sc['assets']), WORK)
for s in fast['shots']:
    s.pop('sfx', None)                        # 音は後で作る
fast.pop('bgm', None)
fj = os.path.join(WORK, 'base_40fps.json')
json.dump(fast, open(fj, 'w'), ensure_ascii=False)
v40 = os.path.join(WORK, 'base_40fps.mp4')
if not os.path.exists(v40):
    subprocess.run(['python3', ROOT + '/shorts-kit/chart_short.py', fj, '--out', v40], check=True)

if not os.path.exists(V15):
    base = dict(fast, fps=60)
    bj = os.path.join(WORK, 'base_60fps.json')
    json.dump(base, open(bj, 'w'), ensure_ascii=False)
    subprocess.run(['python3', ROOT + '/shorts-kit/chart_short.py', bj, '--out', V15], check=True)

t, starts = 0.0, []
for s in S:
    starts.append(t); t += s['dur']
d12, e12 = starts[9], starts[10]
parts = [  # (入力, 開始, 終わり, 速さ)
    (v40, 0.0, d12, SPEED), (V15, d12, e12, 1.0), (v40, e12, t, SPEED)]
fc, ins = [], []
for k, (src, a, b, sp) in enumerate(parts):
    i = 0 if src == v40 else 1
    if sp == 1.0:
        fc.append(f'[{i}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[p{k}]')
    else:                                     # 40fps の 1 コマを 60fps の 1 コマとして並べる = 1.5 倍
        fc.append(f'[{i}:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{sp},fps=60[p{k}]')
fc.append(''.join(f'[p{k}]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v]')
vid = os.path.join(WORK, 'video.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', v40, '-i', V15, '-filter_complex', ';'.join(fc), '-map', '[v]',
                '-r', '60', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], check=True)

# 新しい時間軸
nd = [s['dur'] if i in KEEP else s['dur'] / SPEED for i, s in enumerate(S)]
ns = list(np.cumsum([0] + nd[:-1]))
dur = float(sum(nd))
n = int(round(dur * SR))
print('新しい尺', round(dur, 3), '各カットの頭', [round(x, 2) for x in ns])


def at(i, x):
    return ns[i] + (x if i in KEEP else x / SPEED)


# ---- 2. 効果音(同じ音を新しい時刻に) ----
sfx = np.zeros(n + SR)
for i, s in enumerate(S):
    for name, a, vol in s.get('sfx', []):
        x = se.get(name) * vol
        j = int(at(i, a) * SR)
        sfx[j:j + len(x)] += x[:len(sfx) - j]
sfx = sfx[:n]


# ---- 3. 声 ----
def tts(text, speed):
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        VV + '/audio_query?' + urllib.parse.urlencode({'text': text, 'speaker': SPK}), method='POST')))
    q.update(speedScale=speed, prePhonemeLength=0.02, postPhonemeLength=0.05)
    b = urllib.request.urlopen(urllib.request.Request(VV + f'/synthesis?speaker={SPK}', data=json.dumps(q).encode(),
                                                      headers={'Content-Type': 'application/json'})).read()
    w = wave.open(io.BytesIO(b))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr = w.getframerate()
    return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)


voice = np.zeros(n)
prev_end, log = 0.0, []
for i in sorted(SAY):
    st = max(ns[i] + 0.05, prev_end + 0.08)           # 前の声と重ねない
    if i == len(S) - 1:
        room = dur - 0.15 - st
    else:
        room = ns[i] + nd[i] - 0.1 - st                  # そのカットの中で言い終える
    x = tts(SAY[i], BASE_SPEED)
    sp = BASE_SPEED
    if len(x) / SR > room:
        sp = min(MAX_SPEED, BASE_SPEED * (len(x) / SR) / max(room, 0.1))
        x = tts(SAY[i], sp)
    if i == len(S) - 1 and st + len(x) / SR > dur - 0.15:  # 最後は終わりに間に合うよう前倒し
        st = dur - 0.15 - len(x) / SR
    j = int(st * SR)
    voice[j:j + len(x)] += x[:n - j]
    log.append((i, round(st, 2), round(st + len(x) / SR, 2), round(ns[i], 2), round(ns[i] + nd[i], 2), round(sp, 2)))
    prev_end = st + len(x) / SR
voice = voice / (np.max(np.abs(voice)) or 1) * 0.9
print('声: (カット, 声の始め, 声の終わり, カットの頭, カットの終わり, 速さ)')
for r in log:
    print(' ', r, 'はみ出し %.2f 秒' % max(0, r[2] - r[4]) if r[2] > r[4] else '')

# ---- 4. BGM(A lofi)----
M = {'Q': ns[2], 'S': ns[3], 'D': ns[9], 'END': ns[10]}
L, R = bgm3.song_A(dur, M)
L, R = L[:n], R[:n]
L, R = L * 0, R * 0                  # 2026-12-14 ユーザー指示「1208はbgmなしで」(声と効果音だけ)
fade = np.minimum(1, np.minimum(np.arange(n) / SR / 0.05, (dur - np.arange(n) / SR) / 1.2))


def gate(x, thr_db, hold):
    w = int(0.02 * SR)
    lvl = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, mode='same'))
    on = lvl > 10 ** (thr_db / 20)
    on = np.convolve(on.astype(float), np.ones(int(hold * SR)), mode='full')[:len(on)] > 0
    pre = int(0.03 * SR)
    return np.concatenate([on[pre:], np.zeros(pre, bool)]) | on


g_db = np.where(gate(voice, -40, 0.15), -6.0, 0.0) + np.where(gate(sfx, -40, 0.25), -9.0, 0.0)
g_db = np.maximum(g_db, -12.0)
k = int(0.05 * SR)
duck = np.convolve(10 ** (g_db / 20), np.ones(k) / k, mode='same')
v_rms = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2))
m_rms = np.sqrt(np.mean((L ** 2 + R ** 2) / 2)) or 1
g = v_rms * 10 ** (-14 / 20) / m_rms                 # BGM は声より 14dB 小さく(声の間はさらに 6dB)
# 声の間は効果音も 6dB 下げる(1121 v16 で声が埋もれた所があった)
sfx_duck = np.convolve(np.where(gate(voice, -40, 0.1), 10 ** (-6 / 20), 1.0), np.ones(k) / k, mode='same')
sfx = sfx * sfx_duck
mixL = voice + sfx + L * g * duck * fade
mixR = voice + sfx + R * g * duck * fade
pk = max(np.abs(mixL).max(), np.abs(mixR).max())
raw = os.path.join(WORK, 'mix_raw.wav')
bgm3.write_wav(raw, mixL / pk * 0.5, mixR / pk * 0.5)
bgm3.write_wav(os.path.join(WORK, 'voice_only.wav'), voice, voice)

o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
js = json.loads(o[o.rfind('{'):o.rfind('}') + 1])
af = (f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
wav = os.path.join(WORK, 'mix.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ar', str(SR), wav], check=True)


def mux():
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)


mux()
i_, p_ = bgm3.lufs(OUT)
if p_ > -1.0:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', f'volume={-1.2 - p_:.2f}dB', wav + '.t.wav'], check=True)
    os.replace(wav + '.t.wav', wav)
    mux()
print('LUFS/peak', bgm3.lufs(OUT))
