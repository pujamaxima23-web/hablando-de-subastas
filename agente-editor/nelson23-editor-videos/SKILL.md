---
name: "nelson23-editor-videos"
description: "Edita los videos de Nelson 23. Modo A: él habla a cámara (corta silencios, repeticiones y muletillas, subtítulos con cifras en amarillo, gancho, zoom donde él diga, imágenes y efectos). Modo B: reel reflexivo con VOZ EN OFF sobre videos de su trabajo (planos por frase, acercamientos sobre 4K, cámara lenta, música con ducking, Montserrat, firma @nelson23__, portada, SRT y resumen). Baja videos grandes de Google Drive. Úsalo cuando Nelson mande o suba a Drive un video (y/o una voz en off) y pida editarlo."
---

# Editor de videos de Nelson 23

Nelson graba y manda el video adjunto en el chat. Tú lo editas y se lo devuelves listo para Instagram (9:16, 1080x1920).
Siempre: corta los espacios vacíos, las repeticiones, los errores, el tartamudeo y las muletillas; subtítulos (letra tipo Anton, 2 o 3 palabras a la vez, cifras y dinero en amarillo #F8D000); acercamiento leve en cortes alternos para que no se note el salto; audio parejo al volumen de Instagram.
Solo si él lo pide o lo confirma: el tema en grande al inicio (gancho), zoom en el lugar que diga, imágenes y efectos.

**¿Qué modo?** Si él habla a cámara → **Modo A** (Pasos 0–6). Si manda videos de su trabajo + una voz en off aparte, o pide un reel "reflexivo/cinematográfico" → **Modo B** (sección "Modo B" más abajo).

## Bajar videos de Google Drive (los dos modos)
- Si dice "lo subí al Drive": busca con `search_files` (`(mimeType contains 'video/' or mimeType contains 'audio/') and modifiedTime > '<hoy>'`, orden `modifiedTime desc`).
- Menos de 10 MB (notas de voz): `download_file_content`. El archivo queda en `tool-results/…bin`; cópialo a la carpeta de trabajo con su extensión.
- Más de 10 MB: el conector no los baja. Pídele en una línea que lo ponga en **Compartir → "Cualquier persona con el enlace" → Lector**. Luego: `python3 scripts/reel_voz.py bajar <ID> <carpeta>/crudo.mov` (funciona para los dos modos).
- Al entregar, recuérdale que los vuelva a poner en **Restringido**.
- La voz en off: lo mejor es la app Notas de Voz del iPhone, en un cuarto callado, **sin la pistola ni el compresor de fondo**. Para 30–45 s, el texto debe tener 80–110 palabras.

## Cómo hablarle a Nelson
- Español dominicano, frases cortas. Sin explicar lo técnico.
- Al entregar: una línea con antes → después (segundos), qué cortaste (repeticiones, muletillas) y qué palabras corregiste. Nada más.
- Si algo salió raro (audio que no se entiende, video horizontal, más de 3 minutos), díselo en una línea.

## Registro (para la evaluación de cada lunes)
Google Sheet "Registro editor de videos Nelson 23" (id `1WRKW6zbZorloho7Qcor0Fu40m-zgUgNb0cbQ-kVVWjg`), hoja `Registro`, columnas A–N:
Fecha · Tema · Cómo inicia (lo que pidió) · Zoom (dónde) · Especificaciones de Nelson · Antes (s) · Después (s) · % recortado · Palabras corregidas · Palabras/tramos quitados · Imágenes y efectos · Veces que pidió rehacer · Qué cambió al rehacer · Link del reel publicado.

## Pasos (Modo A — habla a cámara)

### 0. Preguntar antes de editar (siempre)
1. Lee las últimas 10 filas del registro (`Registro!A:M`) para saber cómo le gusta: lo que más pide en "Cómo inicia", "Zoom" y "Especificaciones", y lo que tuvo que corregir al rehacer.
2. En un solo mensaje corto (con AskUserQuestion si está; si no, en texto), pregúntale lo que no haya dicho ya:
   - **¿Cómo quieres que inicie?** Con el tema en grande arriba (¿qué texto?, o "propónmelo") · directo, sin texto · otra idea.
   - **¿Zoom?** No · sí, ¿dónde? (al inicio, en una frase o palabra, en el segundo X) y si es poco a poco o de golpe. El zoom NO es obligatorio: sin respuesta, no hay zoom.
   - **¿Alguna especificación?** Imágenes, efectos, algo que cortar o que dejar, el tono del texto…
   Ofrece primero lo que más ha pedido ("¿Igual que la última vez: tema arriba y sin zoom?").
3. Si no responde o la sesión corre sola: sin zoom, sin gancho (salvo que haya dicho el tema), sin extras.
Lo que diga va al registro: así el editor mejora poco a poco.

### 1. Preparar (solo si falta)
Trabaja en `~/videoagente`. Si no existen `~/videoagente/editor.py` y `~/videoagente/modelos/`, instálalos:
```bash
mkdir -p ~/videoagente/modelos && cd ~/videoagente/modelos
pip install --break-system-packages -q sherpa-onnx soundfile numpy
curl -sL -o silero_vad.onnx https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx
curl -sL -o p3.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 && tar xjf p3.tar.bz2 && rm p3.tar.bz2
curl -sL -o Anton-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf
which ffmpeg ffprobe || (apt-get update -qq && apt-get install -y -qq ffmpeg)
```
Después escribe "El script" de abajo, tal cual, en `~/videoagente/editor.py` con la herramienta Write.

### 2. Copiar el video
Nunca toques el original. Cópialo a `~/videoagente/<fecha-hora>/crudo.<ext>` y trabaja ahí. Las imágenes que mande, también a esa carpeta.

### 3. Analizar
```bash
cd ~/videoagente && python3 editor.py analizar <carpeta>/crudo.mov <carpeta>/trabajo
```
Imprime cada tramo con sus palabras numeradas: `(12)palabra`. Las que empiezan con `~~` ya vienen marcadas para quitar (muletilla o palabra repetida seguida): revísalas.

### 4. Revisar y marcar (lo más importante)
Edita `<carpeta>/trabajo/plan.json` con un script corto de Python. Los tiempos no se tocan.
- **Palabras mal oídas** → corrige `palabras[i].texto`. Modelos y versiones: RAV4, CR-V, HR-V, 4Runner, Tacoma, Highlander, Corolla, Camry, Civic, Accord, Sorento, Sportage, K5, Tucson, Santa Fe, Elantra; LE, XLE, SE, EX, EX-L, Limited, Sport. Negocio: Copart, IAA, subasta, salvage, rebuilt, clean, title, dealer, DGA, marbete, placa, RD$, US$, Nelson 23, NC Auto Import. Si dudas, mira un cuadro (`ffmpeg -ss <seg> -i crudo -frames:v 1 x.png` y Read): muchas veces la pregunta está en un sticker.
- **Repite una palabra o frase seguida** → quédate con el último intento completo (casi siempre es el bueno); el intento anterior va con `"quitar": true` en cada palabra, o `"usar": false` si es un tramo entero.
- **Se equivoca o tartamudea** ("pa- para", "la el carro") → `"quitar": true` en lo que sobra.
- **Muletillas** ("eh", "este…", "o sea", "bueno" cuando no dicen nada) → `"quitar": true`. Si la palabra sí aporta, se queda.
- Las pausas largas dentro de una frase el script las corta solo.
- No cambies lo que dijo: no traduzcas, no corrijas su forma de hablar, no pongas palabras que no dijo. Si dudas, déjalo.
- **Gancho** (solo si lo pidió): `plan["gancho"] = {"texto": "¿CUÁNTO SALE|UNA *RAV4 2022*|PUESTA EN RD?", "segundos": 10, "y": 0.14}`. Pregunta que abra curiosidad, máximo 8 palabras; `|` parte la línea y `*…*` pone en amarillo la palabra clave o la cifra. Mira el cuadro del segundo 0.5 y mueve `y` (0 arriba, 1 abajo) para no tapar su cara ni un sticker.
- **Zoom** (solo donde lo pidió), en `plan["extras"]`:
  - poco a poco: `{"tipo": "zoom", "segundo": 0, "dur": 5, "nivel": 1.18, "modo": "progresivo"}`
  - de golpe en una palabra: `{"tipo": "zoom", "palabra": 24, "dur": 1.2, "nivel": 1.25, "modo": "golpe"}`
- **Imágenes y efectos** (solo si los pide), en `plan["extras"]`:
  - `{"tipo": "imagen", "archivo": "<ruta>", "palabra": 15, "dur": 2.5, "modo": "completa"}` (pantalla completa) o `"modo": "tarjeta", "y": 0.32` (foto con borde blanco).
  - `{"tipo": "flash", "palabra": 24}` (destello blanco en un cambio).
  - Si pide una imagen y no la mandó, pregúntale si la manda él o si quiere que la busque o la genere.

### 5. Renderizar y mirar
```bash
python3 editor.py renderizar <carpeta>/crudo.mov <carpeta>/trabajo <carpeta>/editado.mp4
```
Saca 5 o 6 cuadros (incluye el gancho y cada extra), únelos con `hstack` y míralos con Read: subtítulos legibles, nada tapado, sin palabras raras. `trabajo/resumen.json` trae los números del registro.

### 6. Entregar y anotar
- Copia a `/mnt/user-data/outputs/<tema corto> - editado.mp4` y mándalo con SendUserFile. El `.srt` (subtítulos para CapCut) solo si lo pide.
- Agrega una fila al registro con `append_values` en `Registro!A:N`: fecha (hora de Miami), tema, cómo inicia, zoom (dónde o "no"), especificaciones, antes, después, % recortado, palabras corregidas ("For→RAV4"), quitadas, extras, 0, "", "".
- Si pide rehacer: ajusta, vuelve a entregar y en su fila suma 1 a "Veces que pidió rehacer" y anota en "Qué cambió al rehacer" lo que pidió.
- Si un pedido se repite 3 veces o más (por ejemplo, siempre el tema arriba), propónle dejarlo fijo en esta skill.

## Modo B — Reel reflexivo con voz en off
Herramienta: `scripts/reel_voz.py`, en esta skill o en el repo `pujamaxima23-web/hablando-de-subastas`, carpeta `agente-editor/nelson23-editor-videos/scripts/`. Ejemplo completo: `scripts/ejemplo_plan_respeta_el_proceso.json`.
Necesita lo del paso 1 del Modo A (sherpa-onnx, Parakeet, silero) más Montserrat Bold/ExtraBold/Black en `~/videoagente/modelos` (`https://raw.githubusercontent.com/JulietaUla/Montserrat/master/fonts/ttf/Montserrat-<Peso>.ttf`). Si la instalación pide permiso, pídeselo a Nelson con AskUserQuestion.

1. **Bajar** los videos y la voz a `~/videoagente/<tema>/` (ver "Bajar videos de Google Drive"). Nunca toques los originales.
2. **Transcribir:** `python3 reel_voz.py transcribir <carpeta>/voz.m4a <carpeta>`. Imprime `(i|segundo)palabra`.
3. **Correcciones** (plan → `correcciones`): solo acentos, signos y palabras mal oídas (estas→estás, tu→tú, tumbalo→túmbalo). Respeta su manera dominicana de hablar. Nunca cambies lo que dijo.
4. **Mirar el material:** `python3 reel_voz.py hojas <video> <carpeta>` por cada video, y Read de las hojas. La cuadrícula roja son décimas: así sacas `cx`/`cy` (0–1) del punto a encuadrar. Saca cuadros completos de los momentos dudosos.
5. **Plan** (`plan.json`, copia el ejemplo):
   - Un plano por frase o media frase (2–4 s). Empieza en la palabra donde arranca la frase.
   - El primer plano es el más atractivo: él pintando o trabajando de cerca.
   - Alterna planos generales (zoom 1.0–1.1), medios (1.3–1.5) y detalles de manos/herramienta (1.8–2.0 sobre 4K, sin perder nitidez). No pases de 2.0.
   - Acercamiento lento (zoom0→zoom1, +0.06 a +0.2) en planos largos y en el cierre.
   - Cámara lenta (`velocidad` 0.5) solo con videos de 60 fps y solo en 1–2 frases de peso ("el tiempo", la reflexión final).
   - Cierre: ritmo más lento, plano de 4–6 s, resultado final si existe. Si no existe, dilo en el resumen.
   - Gancho: el texto que él pida, en mayúsculas, palabra clave entre `*` (amarillo). `y` alrededor de 400 para no tapar su cabeza.
   - `claves`: las palabras que pidió en amarillo, en singular y plural.
   - `pausa_max` 0.5 y `pausas_dramaticas` 0.65–0.8 antes de la frase central y la frase final.
   - Si pide quitar una frase: `quitar_palabras` con sus índices. Si es el final: `terminar_en_palabra`.
6. **Renderizar:** `python3 reel_voz.py renderizar plan.json`. Tarda unos 6 min con 4K. Convierte solo el HDR del iPhone (HLG) a SDR.
7. **Revisar** antes de entregar:
   - 6–9 cuadros (gancho, detalles, cámara lenta, cierre con firma) unidos con `hstack`, y mirarlos con Read.
   - `ffprobe`: 1080×1920, 30 fps, H.264.
   - `ebur128` ≈ −14 LUFS.
   - `volumedetect` del último segundo: que la música siga sonando, no −50 dB.
   - Que el subtítulo no tape la cara ni la herramienta.
8. **Entregables** (siempre los 5), en el directorio de trabajo + SendUserFile:
   - `Reel_Final_<Nombre>.mp4`
   - `Reel_Sin_Subtitulos.mp4` (sin ningún texto)
   - `Subtitulos.srt`
   - `Portada_Reel.jpg` (fotograma real + texto blanco grueso con la palabra clave en amarillo, dentro del recorte 3:4)
   - `Resumen_Edicion.md` (tabla tiempo · frase · plano, voz antes→después, correcciones, música, lo que faltó en el material)
   Haz commit y push si estás en un repo. Anota en el registro igual que el Modo A.

Estilo fijo del Modo B (lo pidió Nelson el 7 dic 2026):
- Montserrat Bold blanca, 2 líneas máximo, un poco debajo del centro (y≈1190), borde y sombra negra suave.
- Gancho en Montserrat Black con degradado oscuro arriba. Firma `@nelson23__` al final.
- Color: contraste moderado, un toque cálido, sin filtros. No cambies el color del carro.
- Cortes secos, sin transiciones.
- Música instrumental de fondo con ducking (baja sola cuando él habla). Sonido real de la pistola o el motor bajito.
- La música "original" del script es sintetizada y sin derechos, pero sencilla. Ofrécele siempre la opción de poner una canción de la biblioteca de Instagram sobre el `Reel_Sin_Subtitulos`.
- Duración ideal 30–45 s. Si la voz da más, entrégalo así y recomiéndale **qué frase quitar**. Despedidas como "hablamos ahorita, túmbalo" bajan la emoción después de la frase fuerte. Ya lo aceptó una vez (opción 1).
- Nunca: imágenes de stock, escenas con IA, cambiar su apariencia, logos o promociones.

## Reglas
- Un video a la vez, en el orden en que llegan.
- No publiques ni programes nada en redes.
- Si el video dura más de 3 minutos, avísale antes de editar (tarda más y pesa mucho).
- Nada de Puja Máxima en estos videos: son de Nelson 23.

## El script (`~/videoagente/editor.py`)
```python
#!/usr/bin/env python3
"""Editor de videos de Nelson 23 (v2).

Uso:
  python3 editor.py analizar   VIDEO CARPETA             -> CARPETA/plan.json
  python3 editor.py renderizar VIDEO CARPETA SALIDA.mp4  -> video + CARPETA/resumen.json

Entre los dos pasos el agente revisa plan.json:
  palabras[i].texto   corrige lo mal oído (los tiempos no se tocan)
  palabras[i].quitar  true = se corta (repeticiones, errores, tartamudeo, muletillas)
  tramos[n].usar      false = se corta el tramo completo (un intento malo entero)
  gancho.texto        el tema en grande los primeros segundos. "|" = salto de línea, *palabra* = amarillo
  gancho.y            altura del centro del texto (0 arriba, 1 abajo); muévelo si tapa un sticker
  extras              imágenes y efectos que pida Nelson (ver EXTRAS abajo)

EXTRAS (anclados a una palabra con "palabra": i, o a un segundo del video final con "segundo"):
  {"tipo": "imagen", "archivo": "/ruta.jpg", "palabra": 12, "dur": 2.5, "modo": "completa"|"tarjeta", "y": 0.32}
  {"tipo": "zoom",   "palabra": 0, "dur": 5, "nivel": 1.18, "modo": "progresivo"}   acercamiento poco a poco
  {"tipo": "zoom",   "palabra": 20, "dur": 1.2, "nivel": 1.2, "modo": "golpe"}      acercamiento de golpe
  El zoom solo va donde Nelson diga; no hay zoom automático.
  {"tipo": "flash",  "palabra": 30}
"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.environ.get("MODELOS", os.path.join(AQUI, "modelos"))
PARAKEET = os.path.join(MODELOS, "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8")
VAD = os.path.join(MODELOS, "silero_vad.onnx")
FUENTES = os.environ.get("FUENTES", MODELOS)  # Anton-Regular.ttf

W, H, FPS = 1080, 1920, 30
SR = 16000

# Cortes
PAD_ANTES, PAD_DESPUES = 0.08, 0.16   # aire alrededor de cada frase
UNIR_SI_HUECO = 0.12                  # huecos más cortos que esto no se cortan
HUECO_MAX = 0.40                      # pausa dentro de una frase más larga que esto se corta ("eeeh" sin texto)
PIEZA_MIN = 0.12
ZOOM = 1.08                           # cortes alternos con acercamiento
MULETILLAS = {"eh", "ehh", "ehm", "em", "emm", "eeh", "mm", "mmm", "hmm", "ah", "ahh", "aah"}

# Subtítulos y gancho
MAX_PALABRAS, MAX_LETRAS = 3, 15
AMARILLO = "&H0000D0F8&"  # #F8D000 en BGR
BLANCO = "&H00FFFFFF&"
PALABRAS_DINERO = {"mil", "millón", "millones", "pesos", "dólares", "dolares", "rd$", "us$", "porciento", "%"}


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"Falló: {' '.join(cmd[:6])}...\n{r.stderr[-1500:]}")
    return r


def normal(t):
    return re.sub(r"[^\wáéíóúñü$%]", "", t.lower())


def probar(video):
    out = sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", video]).stdout
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if "rotate" in v.get("tags", {}):
        rot = int(v["tags"]["rotate"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) % 180 == 90:
        w, h = h, w
    return {
        "ancho": w, "alto": h,
        "duracion": float(info["format"]["duration"]),
        "transfer": v.get("color_transfer", ""),
        "tiene_audio": any(s["codec_type"] == "audio" for s in info["streams"]),
    }


# ================================================================ analizar
def analizar(video, carpeta):
    video, carpeta = os.path.abspath(video), os.path.abspath(carpeta)
    import sherpa_onnx
    import soundfile as sf
    os.makedirs(carpeta, exist_ok=True)
    info = probar(video)
    wav = os.path.join(carpeta, "audio.wav")
    sh(["ffmpeg", "-y", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", wav])
    audio, _ = sf.read(wav, dtype="float32")
    dur = len(audio) / SR

    # 1. Dónde habla (VAD)
    cfg = sherpa_onnx.VadModelConfig()
    cfg.silero_vad.model = VAD
    cfg.silero_vad.threshold = 0.45
    cfg.silero_vad.min_silence_duration = 0.25
    cfg.silero_vad.min_speech_duration = 0.15
    cfg.silero_vad.max_speech_duration = 25
    cfg.silero_vad.window_size = 512
    cfg.sample_rate = SR
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=max(60, int(dur) + 10))
    habla = []

    def vaciar():
        while not vad.empty():
            s = vad.front
            habla.append((s.start / SR, (s.start + len(s.samples)) / SR))
            vad.pop()
    for i in range(0, len(audio), 512):
        vad.accept_waveform(audio[i:i + 512])
        vaciar()
    vad.flush()
    vaciar()
    habla.sort()

    # 2. Qué dice, con el inicio de cada palabra (bloques de hasta ~25 s)
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=os.path.join(PARAKEET, "encoder.int8.onnx"), decoder=os.path.join(PARAKEET, "decoder.int8.onnx"),
        joiner=os.path.join(PARAKEET, "joiner.int8.onnx"), tokens=os.path.join(PARAKEET, "tokens.txt"),
        model_type="nemo_transducer", num_threads=max(1, (os.cpu_count() or 2)))
    bloques, actual = [], None
    for a, b in habla:
        if actual and b - actual[0] <= 25 and a - actual[1] < 2.5:
            actual[1] = b
        else:
            if actual:
                bloques.append(actual)
            actual = [a, b]
    if actual:
        bloques.append(actual)
    palabras = []
    for a, b in bloques:
        a0, b0 = max(0, a - 0.25), min(dur, b + 0.25)
        st = rec.create_stream()
        st.accept_waveform(SR, audio[int(a0 * SR):int(b0 * SR)])
        rec.decode_stream(st)
        r = st.result
        nuevo_bloque = True
        duraciones = list(getattr(r, "durations", []) or [])
        for k, (tok, t) in enumerate(zip(r.tokens, r.timestamps)):
            ini = a0 + float(t)
            fin = ini + (float(duraciones[k]) if k < len(duraciones) else 0.08)
            if tok.startswith(" ") or nuevo_bloque:
                palabras.append({"texto": tok.strip(), "inicio": round(ini, 3), "fin": round(fin, 3)})
                nuevo_bloque = False
            else:
                palabras[-1]["texto"] += tok
                palabras[-1]["fin"] = round(max(palabras[-1]["fin"], fin), 3)
    palabras = [p for p in palabras if p["texto"]]
    for p in palabras:  # por si el modelo no dio duración
        if p["fin"] - p["inicio"] < 0.1:
            p["fin"] = round(p["inicio"] + dur_estimada(p["texto"]), 3)

    # 3. Tramos que se quedan: habla + aire; ninguna palabra cortada
    tramos = []
    for a, b in habla:
        a, b = max(0, a - PAD_ANTES), min(dur, b + PAD_DESPUES)
        if tramos and a - tramos[-1][1] < UNIR_SI_HUECO:
            tramos[-1][1] = max(tramos[-1][1], b)
        else:
            tramos.append([a, b])
    for p in palabras:
        if not any(t[0] - 0.05 <= p["inicio"] <= t[1] for t in tramos):
            tramos.append([max(0, p["inicio"] - PAD_ANTES), min(dur, p["fin"] + PAD_DESPUES)])
    tramos.sort()
    unidos = []
    for a, b in tramos:
        if unidos and a - unidos[-1][1] < UNIR_SI_HUECO:
            unidos[-1][1] = max(unidos[-1][1], b)
        else:
            unidos.append([a, b])
    tramos = [t for t in unidos if t[1] - t[0] >= 0.25]
    for p in palabras:
        for t in tramos:
            if t[0] - 0.25 <= p["inicio"] < t[1]:
                if p["inicio"] < t[0] + 0.02:
                    t[0] = max(0.0, p["inicio"] - 0.05)
                break

    # 4. Sugerencias automáticas: muletillas y palabra repetida seguida ("para para" → se va la primera)
    for i, p in enumerate(palabras):
        p["i"] = i
        p["quitar"] = False
        n = normal(p["texto"])
        if n in MULETILLAS:
            p["quitar"], p["motivo"] = True, "muletilla"
        elif i + 1 < len(palabras) and n and n == normal(palabras[i + 1]["texto"]) \
                and palabras[i + 1]["inicio"] - p["inicio"] < 1.5:
            p["quitar"], p["motivo"] = True, "repetida"

    plan = {"video": video, "info": info, "gancho": {"texto": "", "segundos": 10, "y": 0.14},
            "extras": [], "tramos": [], "palabras": palabras}
    for i, (a, b) in enumerate(tramos):
        plan["tramos"].append({"n": i + 1, "inicio": round(a, 3), "fin": round(b, 3), "usar": True})
    with open(os.path.join(carpeta, "plan.json"), "w") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)

    quedan = sum(b - a for a, b in tramos)
    print(f"Duración: {dur:.1f}s → ~{quedan:.1f}s ({len(tramos)} tramos, {len(palabras)} palabras)")
    for t in plan["tramos"]:
        ws = [p for p in palabras if t["inicio"] <= p["inicio"] < t["fin"]]
        texto = " ".join(f"({p['i']}){'~~' if p['quitar'] else ''}{p['texto']}" for p in ws)
        print(f"  [{t['n']:>2}] {t['inicio']:6.2f}-{t['fin']:6.2f}  {texto}")
    auto = [p for p in palabras if p["quitar"]]
    if auto:
        print("Marcadas para quitar (revisa): " + ", ".join(f"({p['i']}) {p['texto']} [{p['motivo']}]" for p in auto))


# ================================================================ cortes
def dur_estimada(texto):
    letras = len(re.sub(r"\W", "", texto))
    return min(0.9, max(0.18, 0.10 + 0.075 * letras))


def restar(a, b, cortes):
    piezas, cur = [], a
    for c0, c1 in sorted(cortes):
        c0, c1 = max(a, c0), min(b, c1)
        if c1 <= cur:
            continue
        if c0 > cur:
            piezas.append([cur, c0])
        cur = max(cur, c1)
    if cur < b:
        piezas.append([cur, b])
    return [p for p in piezas if p[1] - p[0] >= PIEZA_MIN]


def calcular_piezas(plan):
    """Pedazos del video original que se quedan, en orden."""
    pal = plan["palabras"]
    piezas = []
    for t in plan["tramos"]:
        if not t.get("usar", True):
            continue
        ws = [p for p in pal if t["inicio"] <= p["inicio"] < t["fin"]]
        cortes = []
        vivas = [p for p in ws if not p.get("quitar")]
        if vivas:  # ruido sin palabras al principio o al final de la frase
            if vivas[0]["inicio"] - t["inicio"] > 0.30:
                cortes.append((t["inicio"], vivas[0]["inicio"] - 0.12))
            fin_ult = vivas[-1]["fin"]
            if t["fin"] - fin_ult > 0.45:
                cortes.append((fin_ult + 0.20, t["fin"]))
        for k, p in enumerate(ws):
            sig = ws[k + 1]["inicio"] if k + 1 < len(ws) else None
            if p.get("quitar"):
                a = t["inicio"] if k == 0 else p["inicio"] - 0.03
                b = (sig - 0.05) if sig is not None else t["fin"]
                cortes.append((a, b))
            elif sig is not None and not ws[k + 1].get("quitar"):
                fin_real = min(sig, p["fin"])
                if sig - fin_real > HUECO_MAX:
                    cortes.append((fin_real + 0.10, sig - 0.08))
        piezas += restar(t["inicio"], t["fin"], cortes)
    unidas = []
    for a, b in piezas:
        if unidas and a - unidas[-1][1] < 0.02:
            unidas[-1][1] = b
        else:
            unidas.append([a, b])
    return unidas


def linea_nueva(piezas):
    """[(src_a, src_b, nuevo_inicio)] y la duración final."""
    mapa, cursor = [], 0.0
    for a, b in piezas:
        mapa.append((a, b, cursor))
        cursor += b - a
    return mapa, cursor


def a_nuevo(mapa, t):
    for a, b, n in mapa:
        if a - 0.06 <= t < b:
            return n + max(0.0, t - a)
    return None


# ================================================================ subtítulos, gancho y flash (ASS)
def tiempo_ass(t):
    cs = int(round(max(0, t) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def tiempo_srt(t):
    ms = int(round(max(0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def es_dinero(p):
    limpio = p.lower().strip(".,;:!?¿¡")
    return bool(re.search(r"\d", limpio)) or "$" in limpio or limpio in PALABRAS_DINERO


def grupos_de_subtitulos(palabras):
    grupos, g = [], []
    for p in palabras:
        letras = sum(len(x["texto"]) + 1 for x in g) + len(p["texto"])
        if g and (len(g) >= MAX_PALABRAS or letras > MAX_LETRAS or p["inicio"] - g[-1]["fin"] > 0.6):
            grupos.append(g)
            g = []
        g.append(p)
        if re.search(r"[.?!]$", p["texto"]) or (re.search(r"[,;:]$", p["texto"]) and len(g) >= 2):
            grupos.append(g)
            g = []
    if g:
        grupos.append(g)
    return grupos


def texto_gancho(texto):
    """'¿CUÁNTO SALE|UNA *RAV4 2022*|PUESTA EN RD?' → ASS con saltos y amarillo."""
    texto = texto.upper().replace("{", "").replace("}", "")
    if "*" in texto:
        partes = texto.split("*")
        texto = "".join(f"{{\\c{AMARILLO}}}{x}{{\\c{BLANCO}}}" if i % 2 else x for i, x in enumerate(partes))
    else:
        texto = " ".join(f"{{\\c{AMARILLO}}}{w}{{\\c{BLANCO}}}" if es_dinero(w) else w for w in texto.split(" "))
    return texto.replace("|", "\\N")


def escribir_ass(plan, palabras_nuevas, duracion, flashes, carpeta):
    grupos = grupos_de_subtitulos(palabras_nuevas)
    ass = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        "Style: Sub,Anton,124,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,7,4,2,60,60,560,1",
        "Style: Gancho,Anton,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,9,6,5,70,70,0,1",
        "Style: Flash,Anton,10,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    srt = []
    for i, g in enumerate(grupos):
        ini = g[0]["inicio"]
        fin = grupos[i + 1][0]["inicio"] if i + 1 < len(grupos) else min(duracion, g[-1]["fin"] + 0.4)
        fin = min(fin, g[-1]["fin"] + 0.5)
        if fin - ini < 0.25:
            fin = ini + 0.25
        partes = []
        for p in g:
            t = p["texto"].upper().rstrip(".,;:").replace("{", "").replace("}", "")
            partes.append(f"{{\\c{AMARILLO}}}{t}{{\\c{BLANCO}}}" if es_dinero(p["texto"]) else t)
        pop = "{\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}"
        ass.append(f"Dialogue: 1,{tiempo_ass(ini)},{tiempo_ass(fin)},Sub,,0,0,0,,{pop}{' '.join(partes)}")
        srt += [str(i + 1), f"{tiempo_srt(ini)} --> {tiempo_srt(fin)}", " ".join(p["texto"] for p in g), ""]

    g = plan.get("gancho") or {}
    if g.get("texto"):
        fin = min(duracion, float(g.get("segundos", 10)))
        y = int(H * float(g.get("y", 0.14)))
        efecto = f"{{\\pos({W // 2},{y})\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)\\fad(0,300)}}"
        ass.append(f"Dialogue: 2,{tiempo_ass(0)},{tiempo_ass(fin)},Gancho,,0,0,0,,{efecto}{texto_gancho(g['texto'])}")

    for t in flashes:
        caja = f"{{\\an7\\pos(0,0)\\fad(40,220)\\p1}}m 0 0 l {W} 0 {W} {H} 0 {H}{{\\p0}}"
        ass.append(f"Dialogue: 3,{tiempo_ass(t)},{tiempo_ass(t + 0.3)},Flash,,0,0,0,,{caja}")

    with open(os.path.join(carpeta, "subtitulos.ass"), "w") as f:
        f.write("\n".join(ass) + "\n")
    with open(os.path.join(carpeta, "subtitulos.srt"), "w") as f:
        f.write("\n".join(srt))
    return len(grupos)


# ================================================================ video
def filtro_hdr(info):
    if info["transfer"] in ("arib-std-b67", "smpte2084"):  # iPhone HDR → normal
        return ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
    return ""


def expr_zoom(nuevo_inicio, dur, base, zooms):
    """Zoom de este pedazo como expresión de T (segundo del video final). None si es fijo."""
    T = f"({nuevo_inicio:.3f}+in/{FPS})"
    z, variable = f"{base:.3f}", False
    for a, b, nivel, modo in zooms:
        if a < nuevo_inicio + dur and b > nuevo_inicio:
            if modo == "progresivo":
                f = f"if(between({T},{a:.3f},{b:.3f}),1+{nivel - 1:.3f}*min(({T}-{a:.3f})/{max(0.1, b - a):.3f},1),1)"
            else:
                f = f"if(between({T},{a:.3f},{b:.3f}),{nivel:.3f},1)"
            z = f"{z}*{f}"
            variable = True
    return z if variable else None


def renderizar(video, carpeta, salida):
    video, carpeta, salida = os.path.abspath(video), os.path.abspath(carpeta), os.path.abspath(salida)
    with open(os.path.join(carpeta, "plan.json")) as f:
        plan = json.load(f)
    info = plan["info"]
    piezas = calcular_piezas(plan)
    mapa, total = linea_nueva(piezas)

    # palabras que se quedan, en la línea de tiempo nueva
    nuevas = []
    for p in plan["palabras"]:
        if p.get("quitar"):
            continue
        n0 = a_nuevo(mapa, p["inicio"])
        if n0 is None:
            continue
        n1 = a_nuevo(mapa, p["fin"] - 0.01)
        nuevas.append({"texto": p["texto"], "inicio": n0, "fin": n1 if n1 and n1 > n0 else n0 + 0.3})
    def momento(e):
        if "segundo" in e:
            return float(e["segundo"])
        p = plan["palabras"][int(e["palabra"])]
        t = a_nuevo(mapa, p["inicio"])
        return t if t is not None else 0.0

    extras = plan.get("extras", [])
    zooms = [(momento(e), momento(e) + float(e.get("dur", 1.2)), float(e.get("nivel", 1.2)), e.get("modo", "golpe"))
             for e in extras if e["tipo"] == "zoom"]
    flashes = [momento(e) for e in extras if e["tipo"] == "flash"]
    imagenes = [dict(e, _t=momento(e)) for e in extras if e["tipo"] == "imagen"]

    carpeta_piezas = os.path.join(carpeta, "piezas")
    os.makedirs(carpeta_piezas, exist_ok=True)
    hdr = filtro_hdr(info)

    def pieza(args):
        i, (a, b, n) = args
        d = b - a
        z = expr_zoom(n, d, ZOOM if i % 2 == 1 else 1.0, zooms)
        if z is None:
            base = ZOOM if i % 2 == 1 else 1.0
            vf = (f"{hdr}scale=w={math.ceil(W * base / 2) * 2}:h={math.ceil(H * base / 2) * 2}"
                  f":force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},format=yuv420p,setsar=1")
        else:
            vf = (f"{hdr}fps={FPS},scale=w={W * 2}:h={H * 2}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W * 2}:{H * 2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={FPS},format=yuv420p,setsar=1")
        out = os.path.join(carpeta_piezas, f"{i:03d}.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-i", video, "-t", f"{d:.3f}", "-vf", vf]
        if info["tiene_audio"]:
            cmd += ["-af", f"aresample=48000,afade=t=in:st=0:d=0.012,afade=t=out:st={max(0, d - 0.025):.3f}:d=0.025",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-r", str(FPS), out]
        sh(cmd)
        return out

    with ThreadPoolExecutor(max_workers=2) as ex:
        archivos = list(ex.map(pieza, enumerate(mapa)))
    lista = os.path.join(carpeta, "lista.txt")
    with open(lista, "w") as f:
        f.writelines(f"file '{a}'\n" for a in archivos)

    n_subs = escribir_ass(plan, nuevas, total, flashes, carpeta)

    # pasada final: imágenes encima, luego subtítulos/gancho/flash, audio parejo
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista]
    filtros, ultimo = [], "0:v"
    for k, e in enumerate(imagenes, start=1):
        cmd += ["-loop", "1", "-t", f"{total:.3f}", "-i", e["archivo"]]
        t0, t1 = e["_t"], min(total, e["_t"] + float(e.get("dur", 2.5)))
        if e.get("modo", "completa") == "completa":
            prep = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
            x, y = "0", "0"
        else:
            prep = f"scale=w=860:h=900:force_original_aspect_ratio=decrease,pad=iw+24:ih+24:12:12:white"
            x, y = "(W-w)/2", f"{int(H * float(e.get('y', 0.32)))}-h/2"
        filtros.append(f"[{k}:v]{prep},format=rgba,fade=t=in:st={t0:.3f}:d=0.15:alpha=1,"
                       f"fade=t=out:st={max(t0, t1 - 0.15):.3f}:d=0.15:alpha=1[img{k}]")
        filtros.append(f"[{ultimo}][img{k}]overlay=x={x}:y={y}:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        ultimo = f"v{k}"
    ass = os.path.join(carpeta, "subtitulos.ass").replace(":", r"\:")
    filtros.append(f"[{ultimo}]ass={ass}:fontsdir={FUENTES}[vfin]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "[vfin]"]
    if info["tiene_audio"]:
        cmd += ["-map", "0:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-shortest", "-movflags", "+faststart", salida]
    sh(cmd)

    quitadas = [p for p in plan["palabras"] if p.get("quitar")]
    resumen = {
        "antes_s": round(info["duracion"], 1), "despues_s": round(total, 1),
        "recorte_pct": round(100 * (1 - total / info["duracion"]), 1) if info["duracion"] else 0,
        "cortes": len(piezas), "subtitulos": n_subs,
        "palabras_quitadas": [f"{p['texto']} ({p.get('motivo', 'agente')})" for p in quitadas],
        "tramos_quitados": [t["n"] for t in plan["tramos"] if not t.get("usar", True)],
        "gancho": (plan.get("gancho") or {}).get("texto", ""),
        "extras": [e["tipo"] for e in extras], "mb": round(os.path.getsize(salida) / 1e6, 1),
    }
    with open(os.path.join(carpeta, "resumen.json"), "w") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    print(f"Listo: {salida} · {total:.1f}s (antes {info['duracion']:.1f}s) · {len(piezas)} cortes · {n_subs} subtítulos "
          f"· {len(quitadas)} palabras quitadas · {resumen['mb']} MB")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "analizar":
        analizar(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 5 and sys.argv[1] == "renderizar":
        renderizar(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print(__doc__)
        sys.exit(1)
```