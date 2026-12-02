"""Gerador de posts do @carffcode (v3: visuais variados, cor de destaque única).

Uso:  python3 posts/_gerador/gerar.py conteudo.json pasta_saida/ [preview.jpg]
Gera 01.jpg, 02.jpg, ... (1080x1350) renderizando HTML no Chrome (playwright).

O JSON:
{
  "visual": "poster" | "editorial" | "terminal" | "caderno" | "cartao" | "codigo",
  "cor": 0..4,            # qual paleta do visual (opcional; varia entre posts!)
  "arquivo": "clone.js",  # só aparece no visual terminal
  "slides": [ {...}, ... ]
}

Texto: use **palavra** para destacar na cor de destaque (cada visual destaca de um jeito).
Quebra de linha manual: \\n.

Tipos de slide:
  capa        {"kicker", "titulo", "sub"}
  frase       {"kicker", "texto", "sub"}                    uma afirmação grande
  lista       {"kicker", "titulo", "itens": ["..", ".."]}   numerada, sem caixas (3 a 5 itens)
  codigo      {"kicker", "titulo", "codigo": "..", "legenda"}
  antes_depois{"kicker", "titulo", "antes": "..", "depois": "..", "rotulos": ["antes","depois"], "codigo": true}
  numero      {"kicker", "numero": "12x", "texto"}          um número grande + explicação
  comparacao  {"kicker", "titulo", "esquerda": {"rotulo","itens"}, "direita": {"rotulo","itens"}}
  checklist   {"kicker", "titulo", "itens": [..]}           bom pra fechar post "pra salvar"
  fechamento  {"titulo", "texto"}                            CTA pessoal, curto
Opcional em qualquer slide: "nota": "anotação à mão" (só aparece se sobrar espaço embaixo).

Não use todos os tipos no mesmo post. 1 slide = 1 ideia.
"""
import html
import json
import os
import re
import sys

FONTS = "/usr/share/fonts/truetype/google-fonts"
INTER = "/usr/share/fonts/opentype/inter"

FONT_CSS = f"""
@font-face{{font-family:Anton;src:url('file://{FONTS}/ofl/anton/Anton-Regular.ttf')}}
@font-face{{font-family:ArchivoBlack;src:url('file://{FONTS}/ofl/archivoblack/ArchivoBlack-Regular.ttf')}}
@font-face{{font-family:DMSans;src:url('file://{FONTS}/ofl/dmsans/DMSans[opsz,wght].ttf');font-weight:100 1000}}
@font-face{{font-family:DMSans;font-style:italic;src:url('file://{FONTS}/ofl/dmsans/DMSans-Italic[opsz,wght].ttf');font-weight:100 1000}}
@font-face{{font-family:Lora;src:url('file://{FONTS}/Lora-Variable.ttf');font-weight:400 700}}
@font-face{{font-family:Lora;font-style:italic;src:url('file://{FONTS}/Lora-Italic-Variable.ttf');font-weight:400 700}}
@font-face{{font-family:Anon;src:url('file://{FONTS}/ofl/anonymouspro/AnonymousPro-Regular.ttf')}}
@font-face{{font-family:Anon;font-weight:700;src:url('file://{FONTS}/ofl/anonymouspro/AnonymousPro-Bold.ttf')}}
@font-face{{font-family:Inter;src:url('file://{INTER}/Inter-Regular.otf');font-weight:400}}
@font-face{{font-family:Inter;src:url('file://{INTER}/Inter-Medium.otf');font-weight:500}}
@font-face{{font-family:Inter;src:url('file://{INTER}/Inter-SemiBold.otf');font-weight:600}}
@font-face{{font-family:Inter;src:url('file://{INTER}/Inter-Bold.otf');font-weight:700}}
@font-face{{font-family:Inter;src:url('file://{INTER}/Inter-ExtraBold.otf');font-weight:800}}
@font-face{{font-family:Hand;src:url('file://{FONTS}/ofl/comicrelief/ComicRelief-Bold.ttf')}}
@font-face{{font-family:Mono;src:url('file:///usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')}}
"""

# (fundo, tinta, apagado, destaque, linha)
VISUAIS = {
    "poster": [("#2B4BFF", "#FFFFFF", "#C9D2FF", "#FFE14D", "#FFFFFF"),
               ("#FF5B2E", "#141414", "#3A1A10", "#FFFFFF", "#141414"),
               ("#D7F25C", "#111111", "#3D4A12", "#2B4BFF", "#111111"),
               ("#FFD23F", "#111111", "#5C4A10", "#E63946", "#111111"),
               ("#111111", "#F5F5F0", "#9A9A94", "#FF5B2E", "#F5F5F0")],
    "editorial": [("#F3EEE4", "#1C1A17", "#6B655C", "#C4532D", "#1C1A17"),
                  ("#F3EEE4", "#1C1A17", "#6B655C", "#2F5D50", "#1C1A17"),
                  ("#EFF1EC", "#16211C", "#5D6A62", "#1F4E8C", "#16211C"),
                  ("#F6EFE9", "#2A1D17", "#7A665B", "#8E3B46", "#2A1D17"),
                  ("#1C1A17", "#F3EEE4", "#A69E91", "#E8A04B", "#F3EEE4")],
    "terminal": [("#0B0B0B", "#E8E8E8", "#7A7A7A", "#FFB000", "#2A2A2A"),
                 ("#0B0B0B", "#E8E8E8", "#7A7A7A", "#3DFF8F", "#2A2A2A"),
                 ("#0A0E14", "#E6EDF3", "#7D8590", "#4FD1FF", "#22272E"),
                 ("#100B14", "#EDE6F2", "#857A8C", "#FF6FD8", "#2A2230"),
                 ("#0B0B0B", "#E8E8E8", "#7A7A7A", "#FF5F56", "#2A2A2A")],
    "caderno": [("#F8F5ED", "#1C1C20", "#66666C", "#1D3FAF", "#D6E1EE"),
                ("#F8F5ED", "#1C1C20", "#66666C", "#C0392B", "#D6E1EE"),
                ("#F4F1E6", "#1C1C20", "#66666C", "#1E7B4F", "#D8E4D8"),
                ("#FBF7EE", "#1C1C20", "#66666C", "#6D28D9", "#E2DCEF"),
                ("#F8F5ED", "#1C1C20", "#66666C", "#B45309", "#EADFCB")],
    "cartao": [("#E9EBEF", "#14171A", "#5B6670", "#1D72E8", "#D5D9DF"),
               ("#FFF1E6", "#1F1A16", "#75655A", "#E4572E", "#F0DCCB"),
               ("#E8F5EE", "#13201A", "#58705F", "#11865A", "#CFE6D8"),
               ("#F1ECFF", "#1A1630", "#6A6290", "#6C4DE6", "#DCD3FA"),
               ("#15171A", "#EEF0F2", "#8A939C", "#F5B83D", "#2A2E33")],
    "codigo": [("#5B4BDB", "#FFFFFF", "#D8D3FF", "#FFE14D", "#FFFFFF"),
               ("#0F9D8A", "#FFFFFF", "#CFF3EC", "#14213D", "#FFFFFF"),
               ("#E4572E", "#FFFFFF", "#FFE0D6", "#1B1B1B", "#FFFFFF"),
               ("#2D3142", "#FFFFFF", "#BFC0CC", "#EF8354", "#FFFFFF"),
               ("#F2C14E", "#1B1B1B", "#5A4612", "#1B1B1B", "#1B1B1B")],
}

FONTES = {  # (título, corpo, mono)
    "poster": ("Anton", "DMSans", "Mono"),
    "editorial": ("Lora", "DMSans", "Mono"),
    "terminal": ("Anon", "Anon", "Anon"),
    "caderno": ("Inter", "Inter", "Mono"),
    "cartao": ("Inter", "Inter", "Mono"),
    "codigo": ("ArchivoBlack", "DMSans", "Mono"),
}

KW = {"const", "let", "var", "function", "return", "if", "else", "for", "while", "class", "interface", "type",
      "async", "await", "import", "from", "export", "new", "def", "true", "false", "null", "undefined", "string",
      "number", "boolean", "void", "try", "catch", "throw", "of", "in", "this", "extends", "default", "switch", "case"}
TOKEN = re.compile(r"(//.*$|#.*$|'[^']*'|\"[^\"]*\"|`[^`]*`|\b\w+\b|\s+|.)")


def hl(code):
    out = []
    for line in code.split("\n"):
        parts = []
        for m in TOKEN.finditer(line):
            t = m.group(0)
            rest = line[m.end():]
            e = html.escape(t)
            if t.startswith("//") or (t.startswith("#") and not t.startswith("#{")):
                parts.append(f"<span class=tc>{e}</span>")
            elif t[0] in "'\"`":
                parts.append(f"<span class=ts>{e}</span>")
            elif t in KW:
                parts.append(f"<span class=tk>{e}</span>")
            elif re.fullmatch(r"\w+", t) and rest.lstrip().startswith("("):
                parts.append(f"<span class=tf>{e}</span>")
            elif re.fullmatch(r"[A-Z]\w*|\d+", t):
                parts.append(f"<span class=tn>{e}</span>")
            else:
                parts.append(e)
        out.append("".join(parts) or "&nbsp;")
    return "\n".join(out)


def txt(s):
    s = html.escape(s or "")
    s = re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", s)
    return s.replace("\\n", "<br>").replace("\n", "<br>")


def emblem(color, size):
    def cpath(x0, y0, s, t, c, g):
        cy = y0 + s / 2; ci = max(c - t * 0.4142, 0); xi, yi, si = x0 + t, y0 + t, s - 2 * t
        P = [(x0 + s, cy - g / 2), (x0 + s, y0 + c), (x0 + s - c, y0), (x0 + c, y0), (x0, y0 + c), (x0, y0 + s - c),
             (x0 + c, y0 + s), (x0 + s - c, y0 + s), (x0 + s, y0 + s - c), (x0 + s, cy + g / 2),
             (xi + si, cy + g / 2), (xi + si, yi + si - ci), (xi + si - ci, yi + si), (xi + ci, yi + si), (xi, yi + si - ci),
             (xi, yi + ci), (xi + ci, yi), (xi + si - ci, yi), (xi + si, yi + ci), (xi + si, cy - g / 2)]
        return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in P) + " Z"
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 96 96"><path d="{cpath(0,0,96,22,24,26)}" fill="{color}"/>'
            f'<path d="{cpath(30,30,36,10,9,12)}" fill="{color}"/></svg>')


def css(v, pal):
    bg, ink, muted, acc, rule = pal
    head, body, mono = FONTES[v]
    base = f"""{FONT_CSS}
*{{box-sizing:border-box}} body{{margin:0}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden;background:{bg};color:{ink};font-family:{body};
   padding:150px 90px 170px;display:flex;flex-direction:column;justify-content:center}}
.top{{position:absolute;left:90px;right:90px;top:62px;display:flex;align-items:center;justify-content:space-between;
   font-family:{mono};font-size:24px;color:{muted}}}
.brand{{display:flex;align-items:center;gap:14px;font-family:{body};font-weight:700;letter-spacing:.04em;color:{ink}}}
.foot{{position:absolute;left:90px;right:90px;bottom:62px;display:flex;justify-content:space-between;font-family:{mono};font-size:24px;color:{muted}}}
.k{{font-family:{mono};font-size:28px;color:{muted};margin-bottom:34px;letter-spacing:.04em}}
h1{{font-family:{head};margin:0;font-weight:700;line-height:1.04;letter-spacing:-.01em}}
h2{{font-family:{head};margin:0 0 50px;font-weight:700;font-size:66px;line-height:1.08}}
p{{margin:0}} .sub{{font-size:40px;line-height:1.4;color:{muted};margin-top:40px}}
em{{font-style:normal;color:{acc}}}
.lista .it{{display:flex;gap:34px;padding:30px 0;border-top:2px solid {rule}55;font-size:47px;line-height:1.3}}
.lista .it:last-child{{border-bottom:2px solid {rule}55}}
.lista .num{{font-family:{head};color:{acc};font-size:46px;min-width:70px}}
.check .it{{display:flex;gap:30px;align-items:flex-start;font-size:46px;line-height:1.3;margin:0 0 34px}}
.box{{width:46px;height:46px;border:4px solid {ink};flex:none;margin-top:4px}}
.code{{background:#16181D;color:#E6EDF3;border-radius:22px;padding:40px 44px;font-family:Mono;font-size:30px;line-height:1.6;
   white-space:pre;overflow:hidden}}
.code .bar{{display:flex;gap:12px;margin:-8px 0 26px}} .code .bar i{{width:16px;height:16px;border-radius:50%;background:#3A3F47;display:block}}
.code .tc{{color:#7D8590}} .code .ts{{color:#A5E075}} .code .tk{{color:#C792EA}} .code .tf{{color:#82AAFF}} .code .tn{{color:#F78C6C}}
.leg{{font-size:36px;line-height:1.4;color:{muted};margin-top:40px}}
.ad .lab{{font-family:{mono};font-size:26px;letter-spacing:.1em;text-transform:uppercase;margin:0 0 14px;color:{muted}}}
.ad .lab.ok{{color:{acc}}} .ad .blk{{margin-bottom:40px}}
.ad .txtblk{{font-size:40px;line-height:1.35;padding:28px 34px;border:3px solid {rule}55}}
.numero .big{{font-family:{head};font-size:260px;line-height:.9;color:{acc};margin-bottom:40px}}
.numero .t{{font-size:52px;line-height:1.25;font-weight:600}}
.cmp{{display:grid;grid-template-columns:1fr 1fr;gap:0}}
.cmp .col{{padding:0 40px}} .cmp .col:first-child{{padding-left:0;border-right:3px solid {rule}55}}
.cmp .lab{{font-family:{mono};font-size:28px;letter-spacing:.08em;text-transform:uppercase;color:{muted};margin-bottom:30px}}
.cmp .col:last-child .lab{{color:{acc}}}
.cmp .ci{{font-size:42px;line-height:1.3;margin-bottom:26px}}
.nota{{position:absolute;right:90px;bottom:150px;max-width:600px;font-family:Hand;font-size:40px;line-height:1.25;color:{acc};
   transform:rotate(-3deg);text-align:right}}
.nota svg{{display:block;margin:0 0 8px auto}}
"""
    extra = {
        "poster": f"""h1{{font-family:Anton;font-weight:400;text-transform:uppercase;font-size:150px;line-height:.95;letter-spacing:.005em}}
h2{{font-family:Anton;font-weight:400;text-transform:uppercase;font-size:92px;line-height:.98}}
.frase h1{{font-size:120px}} em{{color:{acc}}}
.lista .num{{font-family:Anton;font-size:64px}} .numero .big{{font-family:Anton;font-size:320px}}
.s:after{{content:'';position:absolute;left:90px;right:90px;top:120px;height:6px;background:{ink}}}""",
        "editorial": f"""h1{{font-size:104px;font-weight:600;line-height:1.05}} h2{{font-size:70px;font-weight:600}}
em{{font-style:italic;color:{acc}}} .k{{font-family:DMSans;text-transform:uppercase;letter-spacing:.2em;font-size:24px;font-weight:600}}
.s:before{{content:'';position:absolute;left:90px;right:90px;top:118px;height:2px;background:{ink}}}
.lista .num{{font-family:Lora;font-style:italic;font-weight:500}}""",
        "terminal": f"""h1{{font-size:92px;font-weight:700;line-height:1.12}} h2{{font-size:60px}}
h1:before,h2:before{{content:'> ';color:{acc}}} .lista .num:before{{content:'['}} .lista .num:after{{content:']'}}
.lista .num{{font-size:40px}} .code{{background:#141414;border:2px solid #2A2A2A;border-radius:6px}}
.s:before{{content:'';position:absolute;inset:0;background:repeating-linear-gradient(0deg,#ffffff06 0 2px,transparent 2px 5px);pointer-events:none}}
.box{{border-radius:0;border-width:3px}}""",
        "caderno": f""".s{{background-image:repeating-linear-gradient(to bottom,transparent 0 56px,{rule} 56px 59px)}}
.s:before{{content:'';position:absolute;left:46px;top:0;bottom:0;width:3px;background:#EFA3A3}}
h1{{font-size:100px;font-weight:800}} h2{{font-weight:800}}
em{{color:{ink};background:linear-gradient(transparent 52%,#FDE04780 52%,#FDE04780 92%,transparent 92%)}}""",
        "cartao": f""".s{{justify-content:center}} .card{{background:{'#1F2226' if bg=='#15171A' else '#FFFFFF'};border-radius:44px;padding:60px 64px;
   box-shadow:0 20px 60px #0000001a}}
.who{{display:flex;align-items:center;gap:24px;margin-bottom:44px}}
.av{{width:96px;height:96px;border-radius:50%;background:{ink};display:flex;align-items:center;justify-content:center}}
.nm{{font-weight:700;font-size:36px}} .hd{{color:{muted};font-size:30px}}
h1{{font-size:70px;font-weight:700;line-height:1.18}} h2{{font-size:56px}} em{{color:{acc}}}
.frase h1{{font-size:64px;font-weight:600}}""",
        "codigo": f"""h1{{font-size:100px;font-weight:400;line-height:1.02}} h2{{font-size:60px;font-weight:400}}
.code{{box-shadow:0 30px 80px #00000040;font-size:31px}} em{{color:{acc}}}""",
    }[v]
    return base + extra


def slide_html(v, pal, s, n, total, arquivo):
    bg, ink, muted, acc, rule = pal
    t = s["tipo"]
    k = f'<div class="k">{txt(s.get("kicker",""))}</div>' if s.get("kicker") else ""
    if t == "capa":
        body = f'{k}<h1>{txt(s["titulo"])}</h1>' + (f'<p class="sub">{txt(s["sub"])}</p>' if s.get("sub") else "")
    elif t == "frase":
        body = f'<div class="frase">{k}<h1>{txt(s["texto"])}</h1>' + (f'<p class="sub">{txt(s["sub"])}</p>' if s.get("sub") else "") + "</div>"
    elif t in ("lista", "pilha", "grade"):
        itens = s.get("itens", [])
        itens = [i if isinstance(i, str) else (i.get("titulo", "") + (": " + i["sub"] if i.get("sub") else "")) for i in itens]
        body = f'{k}<h2>{txt(s.get("titulo",""))}</h2><div class="lista">' + "".join(
            f'<div class="it"><span class="num">{i+1:02d}</span><span>{txt(x)}</span></div>' for i, x in enumerate(itens[:5])) + "</div>"
    elif t == "checklist":
        body = f'{k}<h2>{txt(s.get("titulo",""))}</h2><div class="check">' + "".join(
            f'<div class="it"><span class="box"></span><span>{txt(x)}</span></div>' for x in s.get("itens", [])[:6]) + "</div>"
    elif t == "codigo":
        lines = s["codigo"].split("\n")
        fs = 30 if max(len(l) for l in lines) <= 44 else (26 if max(len(l) for l in lines) <= 52 else 22)
        body = (f'{k}' + (f'<h2>{txt(s["titulo"])}</h2>' if s.get("titulo") else "") +
                f'<div class="code" style="font-size:{fs}px"><div class="bar"><i></i><i></i><i></i></div>{hl(s["codigo"])}</div>' +
                (f'<p class="leg">{txt(s["legenda"])}</p>' if s.get("legenda") else ""))
    elif t == "antes_depois":
        rot = s.get("rotulos", ["antes", "depois"])
        def blk(x, cls):
            if s.get("codigo", True):
                return f'<div class="code" style="font-size:26px;padding:30px 36px">{hl(x)}</div>'
            return f'<div class="txtblk">{txt(x)}</div>'
        body = (f'{k}' + (f'<h2>{txt(s["titulo"])}</h2>' if s.get("titulo") else "") + '<div class="ad">' +
                f'<div class="blk"><div class="lab">✕ {html.escape(rot[0])}</div>{blk(s["antes"],"")}</div>' +
                f'<div class="blk"><div class="lab ok">✓ {html.escape(rot[1])}</div>{blk(s["depois"],"")}</div></div>')
    elif t == "numero":
        body = f'<div class="numero">{k}<div class="big">{html.escape(s["numero"])}</div><p class="t">{txt(s["texto"])}</p></div>'
    elif t in ("comparacao", "colunas"):
        if t == "colunas":
            cols = s["colunas"]
            e = {"rotulo": cols[0].get("titulo", ""), "itens": cols[0].get("itens", [])}
            d = {"rotulo": cols[1].get("titulo", ""), "itens": cols[1].get("itens", [])}
        else:
            e, d = s["esquerda"], s["direita"]
        def col(c):
            return f'<div class="col"><div class="lab">{html.escape(c["rotulo"])}</div>' + "".join(
                f'<div class="ci">{txt(x.lstrip("+−- "))}</div>' for x in c["itens"][:5]) + "</div>"
        body = f'{k}<h2>{txt(s.get("titulo",""))}</h2><div class="cmp">{col(e)}{col(d)}</div>'
    elif t in ("fechamento",):
        body = f'<h1 style="font-size:{"120px" if v=="poster" else "84px"}">{txt(s["titulo"])}</h1>' + (
            f'<p class="sub">{txt(s.get("texto",""))}</p>' if s.get("texto") else "")
    elif t == "destaque":
        body = f'{k}<h2>{txt(s.get("titulo",""))}</h2><p class="sub" style="color:inherit;font-size:46px">{txt(s.get("texto",""))}</p>'
    else:
        raise SystemExit(f"tipo desconhecido: {t}")
    if v == "cartao":
        av = f'<div class="av">{emblem(bg if bg != "#15171A" else "#15171A", 54)}</div>'
        body = f'<div class="card"><div class="who">{av}<div><div class="nm">Carff</div><div class="hd">@carffcode</div></div></div>{body}</div>'
    label = arquivo if v == "terminal" else ""
    top = f'<div class="top"><div class="brand">{emblem(ink, 34)}<span>CARFF</span></div><span>{html.escape(label)}</span></div>'
    foot = f'<div class="foot"><span>@carffcode</span><span>{n}/{total}{"  →" if n == 1 and total > 1 else ""}</span></div>'
    nota = ""
    if s.get("nota"):
        arrow = (f'<svg width="90" height="70" viewBox="0 0 90 70"><path d="M80 62 C 70 30, 40 12, 12 10" fill="none" stroke="{acc}" '
                 f'stroke-width="5" stroke-linecap="round"/><path d="M26 2 L10 10 L24 22" fill="none" stroke="{acc}" stroke-width="5" stroke-linecap="round"/></svg>')
        nota = f'<div class="nota">{arrow}{html.escape(s["nota"])}</div>'
    return f'<div class="s" id="s">{top}<main>{body}</main>{nota}{foot}</div>'


FIT_JS = """() => {
 const s=document.getElementById('s'), m=s.querySelector('main'), n=s.querySelector('.nota');
 // encolhe o conteúdo se passar da área útil
 let sc=1; const maxH=1350-150-170;
 while(m.scrollHeight*sc>maxH && sc>0.6){sc-=0.04; m.style.zoom=sc;}
 if(n){const a=m.getBoundingClientRect(), b=n.getBoundingClientRect(); if(b.top < a.bottom+20) n.remove();}
 return sc;
}"""


def render(data, out, preview=None):
    from playwright.sync_api import sync_playwright
    v = data.get("visual", "editorial")
    pals = VISUAIS[v]
    pal = pals[int(data.get("cor", 0)) % len(pals)]
    style = css(v, pal)
    os.makedirs(out, exist_ok=True)
    total = len(data["slides"])
    paths = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(data["slides"], 1):
            doc = f"<html><head><meta charset='utf-8'><style>{style}</style></head><body>{slide_html(v, pal, s, i, total, data.get('arquivo',''))}</body></html>"
            tmp = f"/tmp/_slide_{i}.html"
            open(tmp, "w", encoding="utf-8").write(doc)
            pg.goto("file://" + tmp)
            pg.wait_for_timeout(250)
            pg.evaluate(FIT_JS)
            p = os.path.join(out, f"{i:02d}.jpg")
            pg.screenshot(path=p, type="jpeg", quality=92, clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            paths.append(p)
        b.close()
    if preview:
        from PIL import Image
        th = [Image.open(p).resize((270, 338)) for p in paths]
        cols = min(4, len(th)); rows = (len(th) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 280 + 10, rows * 348 + 10), (40, 40, 40))
        for i, t in enumerate(th):
            sh.paste(t, (10 + (i % cols) * 280, 10 + (i // cols) * 348))
        sh.save(preview, quality=85)
    return paths


if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    paths = render(data, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "/tmp/preview_carrossel.jpg")
    print("\n".join(paths))
