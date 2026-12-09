"""Gera Reels animados (1080x1920, 30 fps) para o @carffcode.

Uso:  python3 posts/_gerador/video.py roteiro_video.json pasta_saida/
Saída: pasta_saida/reel.mp4 (+ capa.jpg, um quadro forte para o story/capa)

JSON:
{
  "visual": "poster|editorial|terminal|caderno|cartao|codigo",   # mesmas paletas do gerar.py
  "cor": 0..4,
  "cenas": [
    {"tipo": "texto", "linhas": ["Minha API levava", "**2 segundos**"], "dur": 3.5, "legenda": "..."},
    {"tipo": "numero", "de": 2000, "ate": 40, "sufixo": "ms", "texto": "depois de...", "dur": 3.5},
    {"tipo": "diagrama", "nos": ["Cliente", "API", "Cache", "Banco"], "texto": "...", "dur": 5},
    {"tipo": "digitar", "titulo": "cache.js", "codigo": "...", "dur": 7},
    {"tipo": "antes_depois", "antes": "...", "depois": "...", "rotulos": ["antes","depois"], "dur": 5}
  ]
}
- **palavra** = destaque na cor do visual (em texto, numero, diagrama e legenda).
- "legenda" (opcional, toda cena): faixa grande embaixo, pra quem assiste sem som.
- Diagrama: 2 a 5 nós; o último pode ser "pulado" com "atalho": 2 (o pacote volta no nó 2, ex.: cache).
- Código: até ~12 linhas, ~44 caracteres por linha.

NARRAÇÃO (edge-tts, vozes neurais gratuitas da Microsoft):
- "fala" (opcional, toda cena): o texto narrado naquela cena. A cena dura o que a fala precisar
  (no mínimo o "dur"), e o vídeo fica sincronizado com a voz.
- No topo do JSON: "voz" (padrão "pt-BR-AntonioNeural"; também "pt-BR-FranciscaNeural",
  "pt-BR-ThalitaMultilingualNeural") e "velocidade" (padrão "+22%").
- Precisa de internet: `pip install edge-tts --break-system-packages` e acesso ao serviço da Microsoft.
  Se não houver, o vídeo sai SEM narração (só legendas) e o script avisa "SEM_NARRACAO" na saída.
"""
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar import FONT_CSS, VISUAIS, FONTES, TOKEN, KW, emblem  # noqa: E402

W, H, FPS = 1080, 1920, 30


def segs(code):
    out = []
    for li, line in enumerate(code.split("\n")):
        for m in TOKEN.finditer(line):
            t = m.group(0)
            rest = line[m.end():]
            if t.startswith("//"):
                c = "tc"
            elif t[0] in "'\"`":
                c = "ts"
            elif t in KW:
                c = "tk"
            elif re.fullmatch(r"\w+", t) and rest.lstrip().startswith("("):
                c = "tf"
            elif re.fullmatch(r"[A-Z]\w*|\d[\d_]*", t):
                c = "tn"
            else:
                c = ""
            out.append([t, c])
        if li < code.count("\n"):
            out.append(["\n", ""])
    return out


def mark(s):
    s = html.escape(s)
    return re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", s)


def page(data):
    v = data.get("visual", "terminal")
    bg, ink, muted, acc, rule = VISUAIS[v][int(data.get("cor", 0)) % 5]
    head, body, mono = FONTES[v]
    up = "uppercase" if v == "poster" else "none"
    hw = 400 if v in ("poster", "codigo") else 800
    css = f"""{FONT_CSS}
*{{box-sizing:border-box}} body{{margin:0;background:{bg}}}
#v{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{bg};color:{ink};font-family:{body}}}
.top{{position:absolute;left:80px;right:80px;top:150px;display:flex;align-items:center;gap:16px;font-weight:700;font-size:30px;letter-spacing:.05em}}
.hdl{{margin-left:auto;font-family:{mono};font-weight:400;font-size:28px;color:{muted}}}
.sc{{position:absolute;left:80px;right:80px;top:330px;bottom:520px;display:flex;flex-direction:column;justify-content:center}}
em{{font-style:{'italic' if v=='editorial' else 'normal'};color:{acc}}}
.ln{{font-family:{head};font-weight:{hw};font-size:{120 if v=='poster' else 96}px;line-height:1.06;text-transform:{up};opacity:0}}
.big{{font-family:{head};font-weight:{hw};font-size:300px;line-height:1;color:{acc}}}
.t2{{font-size:54px;line-height:1.3;font-weight:600;margin-top:40px;opacity:0}}
.win{{background:#16181D;border-radius:26px;padding:44px 46px;box-shadow:0 30px 80px #0005}}
.bar{{display:flex;gap:12px;align-items:center;margin:-6px 0 30px;color:#7D8590;font-family:Mono;font-size:24px}}
.bar i{{width:16px;height:16px;border-radius:50%;background:#3A3F47;display:block}} .bar span{{margin-left:16px}}
pre{{margin:0;font-family:Mono;font-size:31px;line-height:1.62;color:#E6EDF3;white-space:pre;min-height:60px}}
.tc{{color:#7D8590}} .ts{{color:#A5E075}} .tk{{color:#C792EA}} .tf{{color:#82AAFF}} .tn{{color:#F78C6C}}
.cur{{display:inline-block;width:18px;height:36px;background:{acc};vertical-align:-6px}}
.lab{{font-family:Mono;font-size:30px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:22px}}
.node{{position:absolute;left:50%;transform:translate(-50%,0) scale(.6);width:560px;height:130px;border:5px solid {ink};border-radius:20px;
  display:flex;align-items:center;justify-content:center;font-family:{head};font-weight:{hw};font-size:54px;opacity:0;background:{bg};text-transform:{up}}}
.node.hot{{border-color:{acc};color:{acc}}}
.dot{{position:absolute;width:40px;height:40px;border-radius:50%;background:{acc};opacity:0;box-shadow:0 0 30px {acc}}}
.cap{{position:absolute;left:70px;right:70px;bottom:300px;text-align:center;opacity:0}}
.cap span{{display:inline;background:{ink};color:{bg};font-weight:700;font-size:50px;line-height:1.55;padding:6px 18px;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}}
.cap em{{color:{acc if acc not in (bg,) else ink};font-style:normal}}
"""
    top = f'<div class="top">{emblem(ink, 40)}<span>CARFF</span><span class="hdl">@carffcode</span></div>'
    js = r"""
const S = window.SCENE; const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
function fade(el,t,t0,d=.35,dy=40){const p=ease((t-t0)/d); el.style.opacity=p; el.style.transform=`translateY(${(1-p)*dy}px)`;}
function codeHTML(segs,n){let out='',c=0;for(const [t,k] of segs){if(c>=n)break;let part=t.slice(0,n-c);c+=part.length;
  part=part.replace(/&/g,'&amp;').replace(/</g,'&lt;'); out+=k?`<span class="${k}">${part}</span>`:part;}return out;}
window.setT = (t) => {
  const d=S.dur, root=document.getElementById('sc');
  document.getElementById('v').style.opacity = Math.min(1, t/0.25);
  const cap=document.getElementById('cap'); if(cap) fade(cap,t,0.4,.4,30);
  if(S.tipo==='texto'){ root.querySelectorAll('.ln').forEach((el,i)=>fade(el,t,0.15+i*0.45)); }
  if(S.tipo==='numero'){ const p=ease((t-0.2)/(d*0.5)); const val=S.de+(S.ate-S.de)*p;
    document.getElementById('num').textContent=Math.round(val).toLocaleString('pt-BR')+(S.sufixo||'');
    const t2=document.getElementById('t2'); if(t2) fade(t2,t,d*0.5); }
  if(S.tipo==='digitar'){ const total=S.chars; const n=Math.floor(total*ease((t-0.4)/(d*0.62)));
    const blink=(Math.floor(t*2)%2===0)||n<total; document.getElementById('code').innerHTML=codeHTML(S.segs,n)+(blink?'<span class="cur"></span>':''); }
  if(S.tipo==='antes_depois'){ const sw=d*0.45; const a=document.getElementById('A'), b=document.getElementById('B');
    const pa=ease((t-sw)/0.5); a.style.opacity=1-pa*0.65; a.style.transform=`scale(${1-pa*0.06})`;
    document.getElementById('strike').style.width=(pa*100)+'%';
    const pb=ease((t-sw-0.3)/0.6); b.style.opacity=pb; b.style.transform=`translateY(${(1-pb)*60}px)`; }
  if(S.tipo==='diagrama'){ const N=S.nos.length, step=(d*0.55)/N;
    root.querySelectorAll('.node').forEach((el,i)=>{const p=ease((t-0.2-i*step)/0.35); el.style.opacity=p;
      el.style.transform=`translate(-50%,0) scale(${0.6+0.4*p})`;});
    root.querySelectorAll('.ar').forEach((el,i)=>{const p=ease((t-0.2-(i+0.6)*step)/0.3); el.style.strokeDashoffset=(1-p)*200;});
    const dot=document.getElementById('dot'), ys=S.ys; const t0=0.2+N*step, td=d-t0-0.4;
    const stop = S.atalho!=null ? S.atalho : N-1; const path=[]; for(let i=0;i<=stop;i++)path.push(i); for(let i=stop-1;i>=0;i--)path.push(i);
    const p=(t-t0)/td; if(p>0&&p<1){dot.style.opacity=1; const f=p*(path.length-1), i=Math.floor(f), r=f-i;
      const y=ys[path[i]]+(ys[path[Math.min(i+1,path.length-1)]]-ys[path[i]])*r; dot.style.top=(y+45)+'px';
      root.querySelectorAll('.node').forEach((el,k)=>el.classList.toggle('hot',k===path[Math.round(f)]));} else dot.style.opacity=0;
    const t2=document.getElementById('t2'); if(t2) fade(t2,t,t0); }
};"""
    return css, top, js


def scene_html(data, s, css, top, js):
    t = s["tipo"]
    extra = {}
    if t == "texto":
        inner = "".join(f'<div class="ln">{mark(l)}</div>' for l in s["linhas"])
    elif t == "numero":
        inner = f'<div class="big" id="num"></div>' + (f'<div class="t2" id="t2">{mark(s["texto"])}</div>' if s.get("texto") else "")
    elif t == "digitar":
        sg = segs(s["codigo"])
        extra = {"segs": sg, "chars": sum(len(x[0]) for x in sg)}
        n_lines = s["codigo"].count("\n") + 1
        inner = (f'<div class="win"><div class="bar"><i></i><i></i><i></i><span>{html.escape(s.get("titulo",""))}</span></div>'
                 f'<pre id="code" style="min-height:{int(n_lines*31*1.62)}px"></pre></div>')
    elif t == "antes_depois":
        rot = s.get("rotulos", ["antes", "depois"])
        def win(code, idn, lab, color, strike=False):
            sg = segs(code)
            body = "".join(f'<span class="{k}">{html.escape(x)}</span>' if k else html.escape(x) for x, k in sg)
            st = '<div id="strike" style="position:absolute;left:0;top:50%;height:6px;width:0;background:#FF5F56"></div>' if strike else ""
            return (f'<div id="{idn}" style="margin-bottom:60px;position:relative"><div class="lab" style="color:{color}">{lab}</div>'
                    f'<div class="win" style="position:relative"><pre>{body}</pre>{st}</div></div>')
        acc = VISUAIS[data.get("visual", "terminal")][int(data.get("cor", 0)) % 5][3]
        inner = win(s["antes"], "A", "✕ " + rot[0], "#FF7B72", True) + win(s["depois"], "B", "✓ " + rot[1], acc)
    elif t == "diagrama":
        n = len(s["nos"])
        gap = 210 if n <= 4 else 175
        y0 = 60
        ys = [y0 + i * gap for i in range(n)]
        extra = {"ys": ys, "nos": s["nos"], "atalho": s.get("atalho")}
        nodes = "".join(f'<div class="node" style="top:{y}px">{mark(x)}</div>' for x, y in zip(s["nos"], ys))
        arrows = "".join(f'<line class="ar" x1="460" y1="{y+130+8}" x2="460" y2="{y+gap-8}" stroke="currentColor" stroke-width="6" '
                         f'stroke-dasharray="200" stroke-dashoffset="200"/>' for y in ys[:-1])
        h = ys[-1] + 160
        inner = (f'<div style="position:relative;height:{h}px">{nodes}<svg width="920" height="{h}" style="position:absolute;left:0;top:0;opacity:.6">{arrows}</svg>'
                 f'<div class="dot" id="dot" style="left:440px;top:0"></div></div>' +
                 (f'<div class="t2" id="t2" style="font-size:44px;text-align:center">{mark(s["texto"])}</div>' if s.get("texto") else ""))
    else:
        raise SystemExit("tipo de cena desconhecido: " + t)
    cap = f'<div class="cap" id="cap"><span>{mark(s["legenda"])}</span></div>' if s.get("legenda") else ""
    scene = dict(s); scene.update(extra)
    scene.setdefault("de", 0); scene.setdefault("ate", 0)
    return (f"<html><head><meta charset='utf-8'><style>{css}</style></head><body><div id='v'>{top}"
            f"<div class='sc' id='sc'>{inner}</div>{cap}</div>"
            f"<script>window.SCENE={json.dumps(scene, ensure_ascii=False)};{js}</script></body></html>")


def dur_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def narrar(data, out):
    """Gera um MP3 por cena com "fala". Devolve {indice: (arquivo, duração)} ou {} se não der."""
    falas = {i: s["fala"] for i, s in enumerate(data["cenas"]) if s.get("fala")}
    if not falas:
        return {}
    try:
        import asyncio
        import edge_tts
    except ImportError:
        print("SEM_NARRACAO: edge-tts não instalado (pip install edge-tts --break-system-packages)")
        return {}
    # ambientes com proxy corporativo: usa o proxy e o certificado configurados (sem desligar a verificação)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if os.environ.get("SSL_CERT_FILE"):
        import certifi
        certifi.where = lambda: os.environ["SSL_CERT_FILE"]
    voz = data.get("voz", "pt-BR-AntonioNeural")
    vel = data.get("velocidade", "+22%")
    res = {}
    try:
        async def go():
            for i, t in falas.items():
                f = os.path.join(out, f"_fala{i:02d}.mp3")
                await edge_tts.Communicate(t, voz, rate=vel, proxy=proxy).save(f)
                res[i] = (f, dur_audio(f))
        asyncio.run(go())
    except Exception as e:  # serviço fora do ar ou bloqueado
        print(f"SEM_NARRACAO: {type(e).__name__}: {e}")
        return {}
    return res


def render(data, out):
    from playwright.sync_api import sync_playwright
    os.makedirs(out, exist_ok=True)
    falas = narrar(data, out)
    for i, (f, d) in falas.items():  # a cena acompanha a fala
        c = data["cenas"][i]
        c["dur"] = round(max(float(c.get("dur", 4)), d + 0.7), 2)
    css, top, js = page(data)
    parts = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": H})
        for i, s in enumerate(data["cenas"]):
            f = f"/tmp/_cena_{i}.html"
            open(f, "w", encoding="utf-8").write(scene_html(data, s, css, top, js))
            pg.goto("file://" + f)
            pg.wait_for_timeout(400)
            dur = float(s.get("dur", 4))
            frames = int(round(dur * FPS))
            tmp = os.path.join(out, f"_cena{i:02d}.tmp.mp4")
            ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg",
                                   "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                                   "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for k in range(frames):
                pg.evaluate(f"setT({k / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                if i == 0 and k == int(frames * 0.8):
                    pg.screenshot(path=os.path.join(out, "capa.jpg"), type="jpeg", quality=92)
            ff.stdin.close()
            if ff.wait() != 0:
                raise SystemExit(f"ffmpeg falhou na cena {i}")
            final = tmp.replace(".tmp.mp4", ".mp4")
            os.replace(tmp, final)
            parts.append(final)
        b.close()
    lst = os.path.join(out, "_lista.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    joined = os.path.join(out, "_video.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    total = sum(float(s.get("dur", 4)) for s in data["cenas"])
    reel = os.path.join(out, "reel.mp4")
    # trilha de áudio: a fala de cada cena (começa 0,25 s depois do corte) ou silêncio, no tempo exato da cena
    wavs = []
    for i, s in enumerate(data["cenas"]):
        w = os.path.join(out, f"_aud{i:02d}.wav")
        d = str(float(s.get("dur", 4)))
        if i in falas:
            cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", falas[i][0], "-af", "adelay=250|250,apad,loudnorm=I=-14:TP=-1.5",
                   "-t", d, "-ar", "44100", "-ac", "2", w]
        else:
            cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-t", d, "-i", "anullsrc=r=44100:cl=stereo", w]
        subprocess.run(cmd, check=True)
        wavs.append(w)
    alst = os.path.join(out, "_audios.txt")
    open(alst, "w").write("".join(f"file '{os.path.abspath(w)}'\n" for w in wavs))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined, "-f", "concat", "-safe", "0", "-i", alst,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(total),
                    "-movflags", "+faststart", reel], check=True)
    for p in parts + [lst, joined, alst] + wavs + [f for f, _ in falas.values()]:
        os.remove(p)
    print("NARRADO" if falas else "SEM_NARRACAO")
    return reel


if __name__ == "__main__":
    print(render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]))
