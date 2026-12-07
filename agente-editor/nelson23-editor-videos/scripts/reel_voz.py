#!/usr/bin/env python3
"""Reel reflexivo con VOZ EN OFF — Nelson 23 (modo B del editor).

Uso:
  python3 reel_voz.py bajar ID_DRIVE SALIDA          baja un archivo de Drive compartido "cualquiera con el enlace"
  python3 reel_voz.py transcribir VOZ CARPETA        -> CARPETA/voz.json + palabras numeradas
  python3 reel_voz.py hojas VIDEO CARPETA            -> hojas de cuadros con tiempo y cuadrícula (para escoger planos)
  python3 reel_voz.py renderizar PLAN.json           -> final, sin subtítulos, SRT, portada y resumen.json

PLAN.json (ver ejemplo_plan_respeta_el_proceso.json):
  carpeta, voz, videos {"A": ruta,...}
  correcciones {"i": "texto"}         solo acentos/puntuación/palabras mal oídas; nunca cambiar lo que dijo
  terminar_en_palabra i               (opcional) corta la voz después de la palabra i (se queda la i)
  quitar_palabras [i,...]             (opcional) palabras o frases enteras que Nelson pidió quitar
  pausa_max 0.5, pausas_dramaticas {"i": 0.8}   pausa máxima antes de la palabra i
  planos [[palabra, video, inicio_s, velocidad, zoom0, zoom1, cx, cy], ...]
         el plano empieza cuando arranca esa palabra; zoom 1 = cuadro completo, 2 = recorte nativo en 4K;
         velocidad 0.5 = cámara lenta (solo con videos de 60 fps); zoom0->zoom1 = acercamiento lento
  gancho {"lineas": ["TODOS QUIEREN", "EL *RESULTADO.*"], "segundos": 5, "y": 400}   *x* = amarillo
  claves ["resultados", ...]          palabras en amarillo en los subtítulos
  firma "@nelson23__", cola 2.8       segundos de imagen después de la voz (para la firma)
  musica "original" | ruta.wav/mp3 con licencia | "ninguna"
  ambiente {"video": "B", "desde": 12}  sonido real (pistola, motor) bajito de fondo
  portada {"video": "A", "segundo": 16.3, "zoom": 1.35, "cx": 0.4, "cy": 0.47, "lineas": ["RESPETA EL", "*PROCESO.*"]}
  salidas {"final": "Reel_Final.mp4", "limpio": "Reel_Sin_Subtitulos.mp4", "srt": "Subtitulos.srt", "portada": "Portada.jpg"}
"""
import json, os, re, subprocess, sys
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.environ.get("MODELOS", os.path.expanduser("~/videoagente/modelos"))
W, H, FPS, SR = 1080, 1920, 30, 48000
AMA, BLA = "&H0000D0F8&", "&H00FFFFFF&"
GRADE = ("eq=contrast=1.06:saturation=1.03:gamma=0.98,"
         "colorbalance=rs=0.02:bs=-0.02:rm=0.025:bm=-0.025:rh=0.015:bh=-0.015")
TONEMAP = ("setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv,"
           "zscale=t=linear:npl=180,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FALLO: {' '.join(map(str, cmd))[:400]}\n{r.stderr[-2000:]}")
    return r


def dur(path):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout)


def es_hdr(path):
    t = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
            "-of", "csv=p=0", path]).stdout.strip()
    return t in ("arib-std-b67", "smpte2084")


# ======================================================================= bajar / transcribir / hojas
def bajar(fid, salida):
    sh(["curl", "-sSL", "--max-time", "1200", "-o", salida,
        f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"])
    tipo = sh(["file", "-b", salida]).stdout
    if "HTML" in tipo:
        sys.exit("Drive devolvió una página: el archivo no está en 'Cualquier persona con el enlace'.")
    print(salida, tipo.strip(), f"{os.path.getsize(salida) / 1e6:.0f} MB")


def transcribir(voz, carpeta):
    import sherpa_onnx, soundfile as sf
    os.makedirs(carpeta, exist_ok=True)
    M = os.path.join(MODELOS, "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8")
    wav = os.path.join(carpeta, "voz16k.wav")
    sh(["ffmpeg", "-y", "-v", "error", "-i", voz, "-ac", "1", "-ar", "16000", wav])
    a, _ = sf.read(wav, dtype="float32"); S = 16000
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=M + "/encoder.int8.onnx", decoder=M + "/decoder.int8.onnx", joiner=M + "/joiner.int8.onnx",
        tokens=M + "/tokens.txt", model_type="nemo_transducer", num_threads=os.cpu_count() or 2)
    cfg = sherpa_onnx.VadModelConfig(); cfg.silero_vad.model = os.path.join(MODELOS, "silero_vad.onnx")
    cfg.silero_vad.min_silence_duration = 0.3; cfg.silero_vad.max_speech_duration = 20; cfg.sample_rate = S
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=max(120, len(a) // S + 10)); segs = []

    def vaciar():
        while not vad.empty():
            s = vad.front; segs.append((s.start / S, (s.start + len(s.samples)) / S)); vad.pop()
    for i in range(0, len(a), 512):
        vad.accept_waveform(a[i:i + 512]); vaciar()
    vad.flush(); vaciar()
    words = []
    for s0, s1 in segs:
        a0, b0 = max(0, s0 - 0.2), min(len(a) / S, s1 + 0.2)
        st = rec.create_stream(); st.accept_waveform(S, a[int(a0 * S):int(b0 * S)]); rec.decode_stream(st)
        r = st.result; durs = list(getattr(r, "durations", []) or []); first = True
        for k, (tok, t) in enumerate(zip(r.tokens, r.timestamps)):
            ini = a0 + float(t); fin = ini + (float(durs[k]) if k < len(durs) else 0.08)
            if tok.startswith(" ") or first:
                words.append({"w": tok.strip(), "s": round(ini, 3), "e": round(fin, 3)}); first = False
            else:
                words[-1]["w"] += tok; words[-1]["e"] = round(max(words[-1]["e"], fin), 3)
    words = [w for w in words if w["w"]]
    json.dump({"segs": segs, "words": words}, open(os.path.join(carpeta, "voz.json"), "w"), ensure_ascii=False)
    print(f"Voz {len(a) / S:.1f}s, {len(words)} palabras")
    print(" ".join(f"({i}|{w['s']:.1f}){w['w']}" for i, w in enumerate(words)))


def hojas(video, carpeta):
    os.makedirs(carpeta, exist_ok=True)
    base = os.path.splitext(os.path.basename(video))[0]
    d = dur(video); paso = max(2, round(d / 16))
    out = os.path.join(carpeta, f"hoja_{base}.jpg")
    sh(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf",
        f"fps=1/{paso},scale=300:-2,drawgrid=w=iw/10:h=ih/10:t=1:c=red@0.5,"
        f"drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black,tile=8x2",
        "-frames:v", "1", out])
    print(out, f"(un cuadro cada {paso}s; cuadrícula = décimas para cx/cy)", "HDR" if es_hdr(video) else "SDR")


# ======================================================================= renderizar
def renderizar(plan_path):
    P = json.load(open(plan_path))
    D = P["carpeta"]; T = os.path.join(D, "trabajo"); os.makedirs(T, exist_ok=True)
    rp = lambda x: x if os.path.isabs(x) else os.path.join(D, x)
    SRC = {k: rp(v) for k, v in P["videos"].items()}
    HDR = {k: es_hdr(v) for k, v in SRC.items()}
    voz = rp(P["voz"])
    out = {k: rp(v) for k, v in P["salidas"].items()}

    # --- palabras
    words = json.load(open(os.path.join(D, "voz.json")))["words"]
    for i, t in P.get("correcciones", {}).items():
        words[int(i)]["w"] = t
    if P.get("terminar_en_palabra") is not None:
        words = words[:int(P["terminar_en_palabra"]) + 1]
    quitar = set(int(i) for i in P.get("quitar_palabras", []))
    for i, w in enumerate(words):
        w["i"] = i

    # --- voz: tramos que se quedan
    gd0 = float(P.get("pausa_max", 0.5))
    especiales = {int(k): float(v) for k, v in P.get("pausas_dramaticas", {}).items()}
    cuts = [(0.0, max(0, words[0]["s"] - 0.35))]
    for k in sorted(quitar):  # palabras quitadas: desde el final de la anterior hasta el inicio de la siguiente
        a = words[k - 1]["e"] + 0.05 if k > 0 else 0
        b = words[k + 1]["s"] - 0.05 if k + 1 < len(words) else words[k]["e"]
        cuts.append((a, b))
    vivas = [w for w in words if w["i"] not in quitar]
    for x, y in zip(vivas, vivas[1:]):
        gd = especiales.get(y["i"], gd0)
        if y["s"] - x["e"] > gd:
            cuts.append((x["e"] + gd * 0.6, y["s"] - gd * 0.4))
    end_voice = min(dur(voz), vivas[-1]["e"] + 0.45)
    cuts.sort()
    keep, cur = [], 0.0
    for a, b in cuts:
        if a > cur: keep.append((cur, a))
        cur = max(cur, b)
    keep.append((cur, end_voice))
    nuevo = lambda t: t - sum(max(0, min(b, t) - a) for a, b in keep_gaps(keep, end_voice) if a < t)
    for w in words:
        w["ns"], w["ne"] = nuevo(w["s"]), nuevo(w["e"])
    words = vivas
    VOICE = sum(b - a for a, b in keep)
    TOTAL = VOICE + float(P.get("cola", 2.8))
    print(f"voz {dur(voz):.1f}s -> {VOICE:.1f}s ; reel {TOTAL:.1f}s")

    parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                    f"afade=t=out:st={b - a - 0.02:.3f}:d=0.02[p{i}];" for i, (a, b) in enumerate(keep))
    fc = parts + "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1," \
        "aresample=48000,highpass=f=75,afftdn=nf=-28:nr=10,equalizer=f=220:t=q:w=1.2:g=-2," \
        "equalizer=f=3300:t=q:w=1.5:g=2.5,equalizer=f=9000:t=q:w=1:g=1," \
        "acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=2,loudnorm=I=-16:TP=-2:LRA=9[v]"
    sh(["ffmpeg", "-y", "-v", "error", "-i", voz, "-filter_complex", fc, "-map", "[v]", "-ac", "1",
        os.path.join(T, "voz_edit.wav")])

    # --- planos
    byi = {w["i"]: w for w in words}
    planos = P["planos"]
    starts = [0.0] + [max(0.0, byi[p[0]]["ns"] - 0.10) for p in planos[1:]]
    starts = [round(x * FPS) / FPS for x in starts]
    ends = starts[1:] + [round(TOTAL * FPS) / FPS]
    files = []
    for i, (p, a, b) in enumerate(zip(planos, starts, ends)):
        _, src, s0, sp, z0, z1, cx, cy = p
        n = round((b - a) * FPS)
        necesita = s0 + (b - a) * sp
        if necesita > dur(SRC[src]) + 0.01:
            s0 = max(0, dur(SRC[src]) - (b - a) * sp - 0.05)
            print(f"  aviso: plano {i} no alcanzaba; empieza en {s0:.2f}")
        zexp = f"{z0}+({z1 - z0:.4f})*on/{max(1, n - 1)}"
        pts = f"setpts=(PTS-STARTPTS)/{sp}," if sp != 1 else "setpts=PTS-STARTPTS,"
        vf = (f"{pts}fps={FPS},zoompan=z='{zexp}':x='max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))'"
              f":y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS},"
              f"{TONEMAP if HDR[src] else ''}format=yuv420p,{GRADE},setsar=1")
        f = os.path.join(T, f"plano{i:02d}.mp4"); files.append(f)
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{s0:.3f}", "-t", f"{(b - a) * sp + 0.2:.3f}", "-i", SRC[src],
            "-an", "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "15",
            "-r", str(FPS), f])
        print(f"plano {i:2d} {a:5.2f}-{b:5.2f} {src}@{s0} x{sp} z{z0}->{z1}")
    with open(os.path.join(T, "lista.txt"), "w") as fh:
        fh.writelines(f"file '{x}'\n" for x in files)

    # --- música
    mus = P.get("musica", "original")
    mus_path = None
    if mus == "original":
        mus_path = musica_original(T, TOTAL, words)
    elif mus and mus != "ninguna":
        mus_path = os.path.join(T, "musica.wav")
        sh(["ffmpeg", "-y", "-v", "error", "-i", rp(mus), "-t", f"{TOTAL + 1:.2f}", "-af",
            f"afade=t=out:st={TOTAL - 1.6:.2f}:d=1.6,loudnorm=I=-24:TP=-3", "-ar", str(SR), "-ac", "2", mus_path])

    # --- subtítulos y textos
    n_subs = escribir_ass(P, T, words, VOICE, TOTAL, out["srt"])
    degradado(T)

    for con_texto, salida in ((True, out["final"]), (False, out["limpio"])):
        mezclar(P, T, SRC, rp, TOTAL, mus_path, con_texto, salida)
    portada(P, SRC, HDR, out["portada"], T)

    res = {"voz_antes_s": round(dur(voz), 1), "reel_s": round(TOTAL, 1), "planos": len(planos),
           "subtitulos": n_subs, "palabras_corregidas": P.get("correcciones", {}),
           "palabras_quitadas": sorted(quitar), "terminar_en_palabra": P.get("terminar_en_palabra")}
    json.dump(res, open(os.path.join(T, "resumen.json"), "w"), ensure_ascii=False, indent=1)
    print("LISTO", json.dumps(res, ensure_ascii=False))


def keep_gaps(keep, end):
    gaps, cur = [], 0.0
    for a, b in keep:
        if a > cur: gaps.append((cur, a))
        cur = b
    return gaps


def musica_original(T, TOTAL, words):
    """Piano y pads originales en La menor (sin derechos de terceros)."""
    import soundfile as sf
    n = int((TOTAL + 1) * SR); t = np.arange(n) / SR; out = np.zeros(n)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    bar = 4.0
    tA = words[len(words) // 4]["ns"]; tB = words[len(words) * 2 // 3]["ns"]; tC = words[len(words) * 5 // 6]["ns"]
    nivel = lambda s: 0.65 if s < tA else 0.8 if s < tB else 1.0 if s < tC else 0.7

    def env(start, d, att, rel):
        e = np.zeros(n); i0 = int(start * SR); i1 = min(n, int((start + d) * SR))
        if i1 > i0:
            x = np.arange(i1 - i0) / SR; e[i0:i1] = np.minimum(1, x / att) * np.clip((d - x) / rel, 0, 1)
        return e
    k, s = 0, 0.0
    while s < TOTAL + 1:
        ch = prog[k % 4]; e = env(s, bar + 1.0, 1.2, 1.4) * nivel(s)
        for m in ch:
            for dd in (-0.12, 0.12):
                f = midi(m) + dd
                out += e * 0.06 * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t))
        out += e * 0.10 * np.sin(2 * np.pi * midi(ch[0] - 12) * t)
        if s >= bar:
            notas = ch + [ch[0] + 12]; paso = 1.0 if nivel(s) < 1 else 0.5; j, q = 0, 0.0
            while q < bar - 0.01:
                i0 = int((s + q) * SR); L = min(n - i0, int(2.5 * SR))
                if L > 0:
                    x = np.arange(L) / SR; f = midi(notas[j % 4] + 12)
                    tone = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x) + 0.12 * np.sin(6 * np.pi * f * x)
                    out[i0:i0 + L] += 0.05 * nivel(s) * tone * np.exp(-x * 2.2) * np.minimum(1, x / 0.005)
                q += paso; j += 1
        s += bar; k += 1
    out *= np.minimum(1, t / 1.5) * np.clip((TOTAL - t) / 1.6, 0, 1)
    out /= np.abs(out).max() + 1e-9
    raw = os.path.join(T, "musica_raw.wav"); sf.write(raw, np.stack([out, out], 1) * 0.5, SR)
    p = os.path.join(T, "musica.wav")
    sh(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
        "aecho=0.8:0.7:60|130|260:0.35|0.25|0.15,lowpass=f=7000,loudnorm=I=-24:TP=-3", p])
    return p


def ts(t):
    cs = int(round(max(0, t) * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def tsrt(t):
    ms = int(round(max(0, t) * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def amarillo(txt):
    parts = txt.split("*")
    return "".join(f"{{\\c{AMA}}}{x}{{\\c{BLA}}}" if i % 2 else x for i, x in enumerate(parts))


def escribir_ass(P, T, words, VOICE, TOTAL, srt_path):
    claves = set(x.lower() for x in P.get("claves", []))
    gs, g = [], []
    for k, w in enumerate(words):
        g.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        txt = " ".join(x["w"] for x in g)
        if (re.search(r"[.?!,]$", w["w"]) and len(g) >= 3) or nxt is None or len(g) >= 6 \
                or len(txt) + len(nxt["w"]) + 1 > 30 or (nxt["ns"] - w["ne"] > 0.35 and len(g) >= 2):
            gs.append(g); g = []

    def lineas(g):
        toks = [w["w"] for w in g]
        if len(" ".join(toks)) <= 17: return [toks]
        c = min(range(1, len(toks)), key=lambda c: abs(len(" ".join(toks[:c])) - len(" ".join(toks[c:]))))
        return [toks[:c], toks[c:]]
    col = lambda tok: f"{{\\c{AMA}}}{tok}{{\\c{BLA}}}" if re.sub(r"[^\wáéíóúñ]", "", tok.lower()) in claves else tok

    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2",
            "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: Sub,Montserrat,74,&H00FFFFFF,&H00FFFFFF,&H28000000,&H50000000,-1,0,0,0,100,100,0,0,1,3.2,4,5,60,60,0,1",
            "Style: Hook,Montserrat,76,&H00FFFFFF,&H00FFFFFF,&H40000000,&H5A000000,-1,0,0,0,100,100,1,0,1,2.5,4,5,60,60,0,1",
            "Style: Firma,Montserrat,58,&H00FFFFFF,&H00FFFFFF,&H50000000,&H64000000,-1,0,0,0,100,100,2,0,1,2,3,5,60,60,0,1",
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ev, srt = [], []
    for i, g in enumerate(gs):
        a = g[0]["ns"] - 0.03
        b = min(gs[i + 1][0]["ns"] - 0.03 if i + 1 < len(gs) else g[-1]["ne"] + 0.35, g[-1]["ne"] + 0.45)
        ls = lineas(g)
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\pos(540,1190)\\fad(60,60)}}"
                  + "\\N".join(" ".join(col(x) for x in ln) for ln in ls))
        srt += [str(i + 1), f"{tsrt(a)} --> {tsrt(b)}", "\n".join(" ".join(ln) for ln in ls), ""]
    gh = P.get("gancho")
    if gh and gh.get("lineas"):
        txt = "\\N".join(amarillo(l) if l else "{\\fs30} {\\fs76}" for l in gh["lineas"])
        ev.append(f"Dialogue: 2,{ts(0.05)},{ts(float(gh.get('segundos', 5)))},Hook,,0,0,0,,"
                  f"{{\\fnMontserrat Black\\pos(540,{int(gh.get('y', 400))})\\fad(250,450)}}{txt}")
    if P.get("firma"):
        ev.append(f"Dialogue: 2,{ts(VOICE - 0.1)},{ts(TOTAL)},Firma,,0,0,0,,{{\\pos(540,1480)\\fad(500,300)}}{P['firma']}")
    with open(os.path.join(T, "subs.ass"), "w") as f:
        f.write("\n".join(head + ev) + "\n")
    with open(srt_path, "w") as f:
        f.write("\n".join(srt))
    return len(gs)


def degradado(T):
    from PIL import Image
    a = np.zeros((H, W, 4), np.uint8); y = np.arange(H)
    a[..., 3] = (np.clip(1 - (y - 150) / 750, 0, 1) * 120).astype(np.uint8)[:, None]
    Image.fromarray(a, "RGBA").save(os.path.join(T, "grad.png"))


def mezclar(P, T, SRC, rp, TOTAL, mus_path, con_texto, salida):
    ass = os.path.join(T, "subs.ass")
    seg = float((P.get("gancho") or {}).get("segundos", 5))
    v = (f"[1:v]format=rgba,fade=t=out:st={seg - 0.4}:d=0.5:alpha=1[g];[0:v][g]overlay=0:0:enable='lte(t,{seg + 0.2})'[vg];"
         f"[vg]ass={ass}:fontsdir={MODELOS}[vout]") if con_texto else "[0:v]null[vout]"
    ins = ["-f", "concat", "-safe", "0", "-i", os.path.join(T, "lista.txt"),
           "-loop", "1", "-t", f"{TOTAL:.3f}", "-i", os.path.join(T, "grad.png"), "-i", os.path.join(T, "voz_edit.wav")]
    a = "[2:a]aformat=channel_layouts=stereo,asplit=2[voz][sc0];[sc0]apad[sc];"
    mezc, nin = ["[voz]"], 3
    if mus_path:
        ins += ["-i", mus_path]
        a += (f"[{nin}:a]volume=0.85,aformat=channel_layouts=stereo[mus];"
              "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400:makeup=1[musd];")
        mezc.append("[musd]"); nin += 1
    amb = P.get("ambiente")
    if amb:
        d0 = float(amb.get("desde", 0))
        ins += ["-i", SRC[amb["video"]]]
        a += (f"[{nin}:a]atrim={d0}:{d0 + TOTAL + 1},asetpts=PTS-STARTPTS,apad,highpass=f=120,lowpass=f=9000,"
              f"aformat=channel_layouts=stereo,volume='if(lt(t,0.6),0.5,0.12)':eval=frame,"
              f"afade=t=out:st={TOTAL - 2:.2f}:d=2[amb];")
        mezc.append("[amb]"); nin += 1
    a += (f"{''.join(mezc)}amix=inputs={len(mezc)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f},"
          f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
    sh(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", v + ";" + a, "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", salida])
    print("salida", salida)


def portada(P, SRC, HDR, salida, T):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    c = P["portada"]; z = float(c.get("zoom", 1.3)); src = c["video"]
    tmp = os.path.join(T, "portada_src.png")
    sh(["ffmpeg", "-y", "-v", "error", "-ss", str(c["segundo"]), "-i", SRC[src], "-frames:v", "1", "-vf",
        f"crop=iw/{z}:ih/{z}:iw*{c['cx']}-iw/{z}/2:ih*{c['cy']}-ih/{z}/2,scale={W}:{H}:flags=lanczos,"
        f"{TONEMAP if HDR[src] else ''}format=yuv420p,{GRADE}", tmp])
    im = Image.open(tmp).convert("RGBA")
    g = np.zeros((H, W, 4), np.uint8); yy = np.arange(H)
    g[..., 3] = (np.clip(1 - (yy - 200) / 700, 0, 1) * 150).astype(np.uint8)[:, None]
    im = Image.alpha_composite(im, Image.fromarray(g, "RGBA"))
    f = ImageFont.truetype(os.path.join(MODELOS, "Montserrat-Black.ttf"), 150)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); sha = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, d2 = ImageDraw.Draw(ov), ImageDraw.Draw(sha); y = 330
    for linea in c["lineas"]:
        txt = linea.replace("*", ""); col = (248, 208, 0) if "*" in linea else (255, 255, 255)
        size = 150
        while d.textlength(txt, font=f) > W - 80 and size > 80:
            size -= 6; f = ImageFont.truetype(os.path.join(MODELOS, "Montserrat-Black.ttf"), size)
        x = (W - d.textlength(txt, font=f)) / 2
        d2.text((x + 6, y + 8), txt, font=f, fill=(0, 0, 0, 170)); d.text((x, y), txt, font=f, fill=col + (255,))
        y += int(size * 1.17)
    im = Image.alpha_composite(Image.alpha_composite(im, sha.filter(ImageFilter.GaussianBlur(8))), ov)
    im.convert("RGB").save(salida, quality=93)
    print("portada", salida)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "bajar" and len(c) == 3: bajar(c[1], c[2])
    elif c[0] == "transcribir" and len(c) == 3: transcribir(c[1], c[2])
    elif c[0] == "hojas" and len(c) == 3: hojas(c[1], c[2])
    elif c[0] == "renderizar" and len(c) == 2: renderizar(c[1])
    else: print(__doc__); sys.exit(1)
