#!/usr/bin/env python3
"""render.py — render determinista de templates por nicho (TPL-02).

Uso:
  python3 render.py --cliente <cliente.config.json> --nicho <dir del nicho> --out <dir salida>

Produce: <out>/index.html, <out>/analisis/index.html, <out>/links/index.html
El LLM escribe el juicio (config); este script escribe la estructura. Solo stdlib.

Sintaxis de template:
  [[ruta.a.valor]]        inserta con escape HTML
  [[&ruta]]               inserta HTML crudo
  [[#if ruta]]…[[/if]]    bloque condicional (truthy)
  [[#unless r]]…[[/unless]]
  [[#each lista]]…[[/each]]   itera; dentro: [[.]], [[campo]], [[@index]], [[@num]]
"""
import argparse, html, json, os, re, sys, unicodedata
from datetime import date

MESES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
WA_SOFTVIBES = "527295493319"

# ---------------- mini engine ----------------
TAG = re.compile(r"\[\[(#each|#if|#unless|/each|/if|/unless|&)?\s*([^\]]*?)\s*\]\]")

def lookup(stack, path):
    if path == ".": return stack[-1]
    if path.startswith("@"):
        for fr in reversed(stack):
            if isinstance(fr, dict) and path in fr: return fr[path]
        return ""
    cur = None
    for fr in reversed(stack):
        base = fr
        ok = True
        for part in path.split("."):
            if isinstance(base, dict) and part in base: base = base[part]
            else: ok = False; break
        if ok: return base
    return None

def render_str(tpl, stack):
    out, i = [], 0
    while i < len(tpl):
        m = TAG.search(tpl, i)
        if not m: out.append(tpl[i:]); break
        out.append(tpl[i:m.start()])
        kind, arg = m.group(1), m.group(2)
        if kind in ("#each", "#if", "#unless"):
            close = {"#each": "[[/each]]", "#if": "[[/if]]", "#unless": "[[/unless]]"}[kind]
            open_pat = {"#each": "[[#each", "#if": "[[#if", "#unless": "[[#unless"}[kind]
            depth, j, body = 1, m.end(), ""
            while True:
                nxt_open = tpl.find(open_pat, j)
                nxt_close = tpl.find(close, j)
                if nxt_close < 0: raise SystemExit(f"bloque sin cerrar: {kind} {arg}")
                if 0 <= nxt_open < nxt_close:
                    depth += 1; j = nxt_open + len(open_pat)
                else:
                    depth -= 1; j = nxt_close + len(close)
                    if depth == 0:
                        body = tpl[m.end(): nxt_close]
                        break
            val = lookup(stack, arg)
            if kind == "#each":
                if isinstance(val, list):
                    for idx, item in enumerate(val):
                        frame = item if isinstance(item, dict) else {}
                        frame = dict(frame); frame["@index"] = idx; frame["@num"] = idx + 1
                        out.append(render_str(body, stack + [item if not isinstance(item, dict) else frame]))
            elif kind == "#if":
                if val: out.append(render_str(body, stack))
            else:
                if not val: out.append(render_str(body, stack))
            i = j
        else:
            val = lookup(stack, arg)
            s = "" if val is None else str(val)
            out.append(s if kind == "&" else html.escape(s, quote=True))
            i = m.end()
    return "".join(out)

# ---------------- normalización ----------------
def digits(s):
    return re.sub(r"\D", "", s or "")

def wa_num(cfg):
    c = cfg.get("contacto", {})
    for k in ("whatsapp", "whatsapp_sitio", "telefono"):
        d = digits(c.get(k, ""))
        if len(d) == 10: return "52" + d
        if len(d) >= 11: return d
    return ""

def wa_link(num, text):
    from urllib.parse import quote
    return f"https://wa.me/{num}?text={quote(text)}" if num else ""

def pick(d, keys):
    for k in keys:
        if isinstance(d, dict) and d.get(k): return d[k]
    return None

def resolver_paleta(cfg, nicho):
    src = cfg.get("paleta") or cfg.get("paleta_sugerida") or {}
    dflt = nicho.get("paleta_default", {})
    return {
        "primario": pick(src, ["primario", "leaf", "primary", "deep", "dorado"]) or dflt.get("primario", "#0F3D36"),
        "profundo": pick(src, ["profundo", "ink", "deep", "superficie"]) or dflt.get("profundo", "#071D1A"),
        "fondo":    pick(src, ["crema", "cream", "fondo", "bg"]) or dflt.get("fondo", "#F4F7F1"),
        "acento":   pick(src, ["acento_cta", "acento", "gold", "dorado_claro", "dorado", "sand", "accent"]) or dflt.get("acento", "#A18443"),
        "tinta":    pick(src, ["tinta", "papel", "hueso"]) or dflt.get("tinta", "#10201C"),
    }

def normalizar_hallazgos(cfg):
    out = []
    for h in cfg.get("hallazgos", []):
        if isinstance(h, str):
            out.append({"icono": "⚠️", "titulo": h, "detalle": "", "evidencia": "", "solucion": ""})
        else:
            out.append({"icono": h.get("icono", "⚠️"), "titulo": h.get("titulo", ""), "detalle": h.get("detalle", ""),
                        "evidencia": h.get("evidencia", ""), "solucion": h.get("solucion", ""), "gap_ref": h.get("gap_ref", "")})
    return out

def fmt_mxn(n):
    return f"${n:,.0f}"

def construir_contexto(cfg, nicho):
    marca = cfg.get("marca") or cfg.get("nombre", "")
    ciudad = cfg.get("ciudad", "")
    ciudad_corta = ciudad.split(",")[0].strip()
    num = wa_num(cfg)
    copy = nicho.get("copy", {})
    def tpl_txt(s):
        return (s or "").replace("{ciudad}", ciudad_corta).replace("{marca}", marca).replace("{nombre}", cfg.get("nombre", ""))

    cifras = cfg.get("cifras_reales", {})
    contadores = []
    for cdef in nicho.get("contadores", []):
        v = cifras.get(cdef["key"])
        if isinstance(v, (int, float)) and v > 0:
            contadores.append({"n": int(v), "n_fmt": f"{int(v):,}", "label": cdef["label"]})
        if len(contadores) >= 5: break

    productos = []
    for p in cfg.get("productos_estrella", []):
        if isinstance(p, str): p = {"nombre": p}
        nombre = p.get("nombre", "")
        productos.append({**p, "nombre": nombre,
                          "wa_link": wa_link(num, f"Hola {marca}, me interesa: {nombre}")})

    tiers_mxn = cfg.get("tiers_mxn") or nicho.get("tiers_mxn", [2500, 4900, 8900])
    nombres = nicho.get("tiers_nombres", ["Básico", "Recomendado", "Completo"])
    tiers = []
    for i, (nom, precio) in enumerate(zip(nombres, tiers_mxn)):
        tiers.append({"nombre": nom, "precio": fmt_mxn(precio), "destacado": i == 1, "@num": i + 1,
                      "wa_link": wa_link(WA_SOFTVIBES, f"Hola Softvibes, me interesa el plan {nom} ({fmt_mxn(precio)} MXN) para {marca}.")})

    c = cfg.get("contacto", {})
    etiquetas = [("instagram", "Instagram"), ("facebook", "Facebook"), ("tiktok", "TikTok"), ("youtube", "YouTube"),
                 ("linkedin_empresa", "LinkedIn"), ("linkedin_perfil", "LinkedIn"), ("linkedin_personal", "LinkedIn"),
                 ("google_maps", "Google Maps"), ("doctoralia", "Doctoralia"), ("tripadvisor", "Tripadvisor"),
                 ("sitio", "Sitio web")]
    redes, vistos = [], set()
    for k, label in etiquetas:
        v = c.get(k)
        if isinstance(v, list): v = v[0] if v else None
        if v and label not in vistos:
            redes.append({"label": label, "url": v}); vistos.add(label)

    hallazgos = normalizar_hallazgos(cfg)
    hoy = date.today()
    benchmark = cfg.get("benchmark", {})
    competidores = [x if isinstance(x, str) else x.get("nombre", "") for x in cfg.get("competidores", [])]

    diseno = cfg.get("diseno_actual") or {}
    gancho = cfg.get("gancho") or (cfg.get("gancho_personalizacion", {}) or {}).get("principal", "")
    if not isinstance(gancho, str): gancho = (gancho or {}).get("principal", "") if isinstance(gancho, dict) else ""
    deploy = cfg.get("deploy", {})
    return {
        "slug": cfg.get("slug", ""), "nombre": cfg.get("nombre", ""), "marca": marca,
        "nicho_txt": cfg.get("nicho", ""), "ciudad": ciudad, "ciudad_corta": ciudad_corta,
        "anio": hoy.year, "fecha": f"{hoy.day} de {MESES[hoy.month-1]} de {hoy.year}",
        "paleta": resolver_paleta(cfg, nicho),
        "wa_num": num, "wa_link_default": wa_link(num, tpl_txt(copy.get("wa_text_default", f"Hola {marca}, vi su página y quiero más información."))),
        "email": c.get("email", ""), "telefono": c.get("telefono") or c.get("whatsapp", ""),
        "sitio_url": c.get("sitio") or (c.get("sitios") or [""])[0],
        "hero_claim": tpl_txt(copy.get("hero_claim", marca)), "hero_sub": tpl_txt(copy.get("hero_sub", "")),
        "cta": copy.get("cta_principal", "Escríbenos"),
        "contadores": contadores, "productos": productos, "tiers": tiers, "redes": redes,
        "hallazgos": hallazgos, "n_hallazgos": len(hallazgos),
        "fortalezas": cfg.get("fortalezas", []) or (diseno.get("fortalezas_list", []) if isinstance(diseno, dict) else []),
        "fortalezas_txt": diseno.get("fortalezas", "") if isinstance(diseno, dict) else "",
        "benchmark": benchmark, "competidores": competidores,
        "faq": copy.get("faq", []), "personas": cfg.get("personas", []),
        "gancho": gancho, "pendientes": cfg.get("pendientes", []),
        "credenciales": cfg.get("credenciales", []),
        "horario": cfg.get("horario", ""), "direccion": cfg.get("direccion", ""),
        "instagram_url": c.get("instagram", ""),
        "linkedin_url": c.get("linkedin_personal") or c.get("linkedin_perfil") or c.get("linkedin_empresa") or "",
        "demo_url": deploy.get("url_sitio", "../"), "analisis_url": deploy.get("url_analisis", ""),
        "wa_softvibes": WA_SOFTVIBES,
    }

# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cliente", required=True)
    ap.add_argument("--nicho", required=True, help="directorio del nicho (contiene nicho.config.json y *.template.html)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cfg = json.load(open(a.cliente, encoding="utf-8"))
    ndir = a.nicho
    if not os.path.isdir(ndir):
        # acepta el nombre del nicho a secas, resuelto junto a este script
        junto = os.path.join(os.path.dirname(os.path.abspath(__file__)), a.nicho)
        if os.path.isdir(junto): ndir = junto
    nicho = json.load(open(os.path.join(ndir, "nicho.config.json"), encoding="utf-8"))
    ctx = construir_contexto(cfg, nicho)
    stack = [ctx]

    salidas = [("landing.template.html", "index.html"), ("analisis.template.html", os.path.join("analisis", "index.html")),
               ("links.template.html", os.path.join("links", "index.html"))]
    for tpl_name, out_rel in salidas:
        tpl_path = os.path.join(ndir, tpl_name)
        if not os.path.exists(tpl_path): continue
        out_path = os.path.join(a.out, out_rel)
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        htmlout = render_str(open(tpl_path, encoding="utf-8").read(), stack)
        resto = TAG.search(htmlout)
        if resto: print(f"  aviso: token sin resolver en {out_rel}: {resto.group(0)[:60]}", file=sys.stderr)
        open(out_path, "w", encoding="utf-8").write(htmlout)
        print(f"ok {out_path} ({len(htmlout)//1024} KB)")

if __name__ == "__main__":
    main()
