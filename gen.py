#!/usr/bin/env python3
"""Gera o site LKBA (EN na raiz; /pt /es /fr /it). `python3 gen.py --prod` → public/ (links absolutos)."""
import os, re, sys, json, shutil, pathlib, html as H
from content import *

ROOT = pathlib.Path(__file__).parent
PROD = "--prod" in sys.argv
OUT = ROOT / ("public" if PROD else "preview")
SITE = "https://www.lkba.pt"

def file_of(lang, page):
    d = "" if lang == "en" else lang + "/"
    return d + (page + ".html")

def url_of(lang, page):
    base = "/" if lang == "en" else f"/{lang}/"
    p = "" if page == "index" else page
    u = (base + p).rstrip("/") if p else (base.rstrip("/") or "/")
    return u or "/"

class Ctx:
    def __init__(s, lang, page):
        s.lang, s.page = lang, page
        s.cur_file = file_of(lang, page)
    def t(s, key):
        v = S[key]
        return v[s.lang] if isinstance(v, dict) else v
    def tr(s, d):
        return d[s.lang] if isinstance(d, dict) else d
    def href(s, page, lang=None):
        lang = lang or s.lang
        if PROD:
            return url_of(lang, page)
        return os.path.relpath(file_of(lang, page), os.path.dirname(s.cur_file) or ".")
    def a(s, path):
        if PROD:
            return "/assets/" + path
        return os.path.relpath("assets/" + path, os.path.dirname(s.cur_file) or ".")

def L5(en, pt, es, fr, it):
    return {"en": en, "pt": pt, "es": es, "fr": fr, "it": it}

X = {
    "view": L5("View", "Ver", "Ver", "Voir", "Vedi"),
    "selected": L5("Selected projects", "Projetos selecionados", "Proyectos seleccionados", "Projets choisis", "Progetti selezionati"),
    "write": L5("Write to us", "Escreve-nos", "Escríbenos", "Écrivez-nous", "Scrivici"),
    "copy": L5("Copy email", "Copiar email", "Copiar email", "Copier l’email", "Copia email"),
    "copied": L5("Copied", "Copiado", "Copiado", "Copié", "Copiato"),
    "includes": L5("Includes", "Inclui", "Incluye", "Comprend", "Include"),
    "seeproj": L5("View project", "Ver projeto", "Ver proyecto", "Voir le projet", "Vedi il progetto"),
    "nl_h": L5("Before you go.", "Antes de ires.", "Antes de irte.", "Avant de partir.", "Prima di andare."),
    "nl_p": L5("Get LKBA notes: practical ideas on branding and websites for independent businesses, plus our new projects. Once a month at most.", "Recebe as notas da LKBA: ideias práticas sobre marca e websites para negócios independentes, e os nossos projetos novos. No máximo uma vez por mês.", "Recibe las notas de LKBA: ideas prácticas sobre marca y webs para negocios independientes, y nuestros proyectos nuevos. Como mucho una vez al mes.", "Recevez les notes LKBA : des idées concrètes sur l’image de marque et les sites web pour les commerces indépendants, et nos nouveaux projets. Une fois par mois au plus.", "Ricevi le note di LKBA: idee pratiche su brand e siti web per attività indipendenti, e i nostri nuovi progetti. Al massimo una volta al mese."),
    "nl_c": L5("I want to receive LKBA emails and I have read the {priv}. I can unsubscribe at any time. *", "Quero receber os emails da LKBA e li a {priv}. Posso cancelar a qualquer momento. *", "Quiero recibir los emails de LKBA y he leído la {priv}. Puedo darme de baja en cualquier momento. *", "Je souhaite recevoir les emails de LKBA et j’ai lu la {priv}. Je peux me désinscrire à tout moment. *", "Voglio ricevere le email di LKBA e ho letto la {priv}. Posso annullare l’iscrizione in qualsiasi momento. *"),
    "nl_b": L5("Subscribe", "Subscrever", "Suscribirme", "M’inscrire", "Iscrivermi"),
    "nl_ok_t": L5("You’re in.", "Inscrição feita.", "Suscripción hecha.", "C’est fait.", "Iscrizione fatta."),
    "nl_ok": L5("Thank you. The first notes will reach your inbox soon.", "Obrigado. As primeiras notas chegam em breve ao teu email.", "Gracias. Las primeras notas llegarán pronto a tu email.", "Merci. Les premières notes arriveront bientôt dans votre boîte mail.", "Grazie. Le prime note arriveranno presto nella tua email."),
    "how": L5("How it works", "Como funciona", "Cómo funciona", "Comment ça marche", "Come funziona"),
}
def x(c, k): return X[k][c.lang]

NAV = [("index", "nav_home"), ("work", "nav_work"), ("services", "nav_services"), ("studio", "nav_studio"), ("check-up", "nav_checkup"), ("contact", "nav_contact")]
HERO_IMG = {"macaffe": "macaffe-hero", "gemelle": "gemelle-packaging", "espinho-surfinn": "esc-hero", "style-vanessa-bresciani": "style-hero", "cafe-con-ron": "cafeconron-card", "minuit": "minuit-card"}
IMG_AR = {}
try:
    from PIL import Image
    for f in (ROOT / "assets/img").glob("*.webp"):
        if not f.stem.endswith("-sm"):
            w, h = Image.open(f).size; IMG_AR[f.stem] = (w, h)
except Exception:
    pass
def wh(name):
    w, h = IMG_AR.get(name, (1600, 1066)); return f'width="{w}" height="{h}"'

def head(c, title, desc, img="og.jpg", dark=False):
    alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE}{url_of(l, c.page)}">' for l in LANGS)
    i18n = {"search": {"en": "Search country or code", "pt": "Procurar país ou indicativo", "es": "Buscar país o prefijo", "fr": "Chercher un pays ou un indicatif", "it": "Cerca paese o prefisso"}[c.lang],
            "none": {"en": "No results", "pt": "Sem resultados", "es": "Sin resultados", "fr": "Aucun résultat", "it": "Nessun risultato"}[c.lang],
            "need": c.t("f_need"), "err": c.t("f_err"), "view": x(c, "view"), "copied": x(c, "copied")}
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[c.lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="claude:search" content="Site da LKBA, estúdio de identidade visual e web design, em cinco línguas. Abertura escura com transições líquidas em WebGL entre fotografias reais de projetos, grelha editorial assimétrica, sites em molduras de browser empilhadas, serviços, check-up grátis, contacto e páginas de caso para cada projeto.">
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{H.escape(desc)}">
<link rel="canonical" href="{SITE}{url_of(c.lang, c.page)}">
{alts}<link rel="alternate" hreflang="x-default" href="{SITE}{url_of("en", c.page)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="LKBA">
<meta property="og:title" content="{H.escape(title)}"><meta property="og:description" content="{H.escape(desc)}">
<meta property="og:url" content="{SITE}{url_of(c.lang, c.page)}"><meta property="og:image" content="{SITE}/assets/img/{img}">
<meta property="og:locale" content="{OG_LOCALE[c.lang]}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#161515">
<link rel="icon" href="{c.a('favicon.png')}" type="image/png"><link rel="apple-touch-icon" href="{c.a('apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@200;300;400&family=Hanken+Grotesk:wght@400;500&display=swap">
<link rel="stylesheet" href="{c.a('site.css')}">
<script>window.LKI18N={json.dumps(i18n, ensure_ascii=False)};document.documentElement.classList.add('js')</script>
</head>
<body class="{"dtop" if dark else ""}">
'''

def langsw(c):
    pg = "index" if c.page == "404" else c.page
    return "".join((f'<b>{l.upper()}</b>' if l == c.lang else f'<a href="{c.href(pg, l)}" lang="{HTML_LANG[l]}" title="{LANG_NAMES[l]}">{l.upper()}</a>') for l in LANGS)

def header(c):
    sect = c.page.split("/")[0]
    li = "".join(f'<li><a href="{c.href(p)}"{" aria-current=page" if p == sect else ""}>{c.t(k)}</a></li>' for p, k in NAV[1:])
    ml = "".join(f'<a href="{c.href(p)}">{c.t(k)}</a>' for p, k in NAV)
    return f'''<header id="top"><div class="bar">
<a class="logo" href="{c.href("index")}" aria-label="LKBA"><img class="l-dark" src="{c.a("img/lkba_logo_cinza-escuro.png")}" alt="LKBA" width="200" height="52"><img class="l-light" src="{c.a("img/lkba_logo_creme.png")}" alt="" width="200" height="52"></a>
<nav aria-label="Main"><ul>{li}</ul></nav>
<div class="right"><span class="langs">{langsw(c)}</span><a class="btn btn-s" href="{c.href("contact")}">{c.t("cta_start")}</a>
<button class="burger" id="burger" aria-label="{c.t("menu")}" aria-expanded="false" aria-controls="mnav"><span></span><span></span></button></div>
</div></header>
<nav class="mnav" id="mnav" aria-label="Menu">{ml}<span class="langs">{langsw(c)}</span></nav>
<main>
'''

MARK = open(ROOT / "assets/lkba-mark.svg").read().replace('<svg ', '<svg class="fmark" role="img" aria-label="LKBA" ').replace('fill="#E0D9CC"', 'fill="currentColor"')

def footer(c):
    nav = "".join(f'<li><a href="{c.href(p)}">{c.t(k)}</a></li>' for p, k in NAV)
    return f'''</main>
<footer class="sitef"><div class="g">
<div class="fcol fcol-a"><p class="ftag">{c.t("about_line")}</p></div>
<div class="fcol"><h4>{c.t("f_nav")}</h4><ul>{nav}</ul></div>
<div class="fcol"><h4>{c.t("f_contact")}</h4><ul><li class="sel">{EMAIL}</li><li><a href="{CAL}" target="_blank" rel="noopener">{c.t("cta_call")}</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram @by.lkba</a></li></ul></div>
<div class="fcol"><h4>{c.t("nav_studio")}</h4><ul><li>Porto</li><li>Lago di Garda</li><li>Miami</li></ul></div>
</div>
{MARK}
<div class="g legal"><span class="links"><a href="{c.href("privacy")}">{c.t("privacy")}</a><a href="{c.href("cookies")}">{c.t("cookies")}</a><a href="{c.href("terms")}">{c.t("terms")}</a><a href="{c.href("legal-notice")}">{c.t("legal")}</a><a href="{LIVRO}" target="_blank" rel="noopener">Livro de Reclamações</a><button type="button" class="linkbtn" data-cookie-open>{c.t("cookie_settings")}</button></span>
<span>{c.t("operator")} © 2026</span></div>
</footer>
<div class="cursor" aria-hidden="true"><span></span></div>
{overlays(c)}{three(c)}<script src="{c.a("site.js")}"></script><script src="{c.a("motion.js")}"></script>
</body></html>
'''

def three(c):
    if c.page != "index":
        return ""
    return f'<script src="{c.a("film.js")}"></script>'

def overlays(c):
    def ck(key, name, desc, fixed=False):
        inp = '<input type="checkbox" checked disabled>' if fixed else f'<input type="checkbox" data-ck="{key}">'
        return f'<label class="ck"><span><b>{name}</b><small>{desc}</small></span>{inp}</label>'
    return (f'<div class="cookie" id="cookiebar" hidden role="region" aria-label="Cookies"><div class="cookie-in"><div><b>{c.t("ck_bar_t")}</b><p>{c.t("ck_bar_p")} <a href="{c.href("cookies")}">{c.t("learn_more")}</a></p></div>'
            f'<div class="cookie-btns"><button type="button" class="btn btn-s" data-cookie-open>{c.t("ck_settings")}</button><button type="button" class="btn btn-s" data-cookie="reject">{c.t("ck_reject")}</button><button type="button" class="btn btn-s btn-d" data-cookie="all">{c.t("ck_accept")}</button></div></div></div>'
            f'<div class="modal" id="cookiemodal" hidden role="dialog" aria-modal="true" aria-labelledby="ck-title"><div class="modal-bg" data-close></div><div class="modal-box">'
            f'<button type="button" class="x" data-close aria-label="{c.t("close")}">&times;</button><h3 id="ck-title">{c.t("cookie_settings")}</h3><div class="cks">'
            + ck("", c.t("ck_ess"), c.t("ck_ess_d"), True) + ck("analytics", c.t("ck_an"), c.t("ck_an_d")) + ck("marketing", c.t("ck_mk"), c.t("ck_mk_d")) +
            f'</div><div class="cookie-btns"><button type="button" class="btn btn-s" data-cookie="save">{c.t("ck_save")}</button><button type="button" class="btn btn-s btn-d" data-cookie="all">{c.t("ck_accept")}</button></div></div></div>\n'
            + f'<div class="modal nl" id="nlmodal" hidden role="dialog" aria-modal="true" aria-labelledby="nl-title"><div class="modal-bg" data-close></div><div class="modal-box">'
            f'<button type="button" class="x" data-close aria-label="{c.t("close")}">&times;</button>{MARK}<h3 id="nl-title">{x(c, "nl_h")}</h3><p class="nl-p">{x(c, "nl_p")}</p>'
            f'<form class="cform" data-form="newsletter" data-nl data-title="{H.escape(x(c, "nl_ok_t"))}" data-contact="{H.escape(x(c, "nl_ok"))}" novalidate style="grid-template-columns:1fr">'
            f'<div class="field"><label for="nl-name">{c.t("f_name")} *</label><input id="nl-name" required autocomplete="name"></div>'
            f'<div class="field"><label for="nl-mail">{c.t("f_email")} *</label><input id="nl-mail" type="email" required autocomplete="email"></div>'
            f'<div class="field">{TEL(c, "nl-tel")}</div>'
            f'<label class="check"><input type="checkbox" required data-consent="marketing"><span>{x(c, "nl_c").replace("{priv}", f"<a href={chr(34)}{c.href(chr(112)+chr(114)+chr(105)+chr(118)+chr(97)+chr(99)+chr(121))}{chr(34)}>{c.t(chr(112)+chr(114)+chr(105)+chr(118)+chr(95)+chr(108)+chr(105)+chr(110)+chr(107))}</a>")}</span></label>'
            f'<div><button class="btn btn-d" type="submit">{x(c, "nl_b")}</button></div></form></div></div>\n')

def btn(c, key, href, dark=False):
    ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="btn{" btn-d" if dark else ""}" href="{href}"{ext}>{c.t(key)}</a>'

def ctas(c, *items):
    return '<div class="ctas">' + "".join(btn(c, key, href, dark) for _, key, href, dark in items) + "</div>"

# ---------------------------------------------------------------- blocks
LAYOUT = ["w-a", "w-b", "w-c", "w-d", "w-e", "w-f"]
def work_grid(c, items=PROJECTS):
    out = []
    for i, p in enumerate(items):
        lay = LAYOUT[i % 6]
        img = HERO_IMG[p["slug"]] if lay in ("w-a", "w-d") else p["card"]
        out.append(f'<a class="wk {lay}" href="{c.href("work/" + p["slug"])}" data-cursor>'
                   f'<div class="fig rx"><img src="{c.a("img/" + img + ".webp")}" alt="{H.escape(p["name"])}" {wh(img)} loading="lazy"></div>'
                   f'<div class="cap"><h3>{p["name"]}</h3><span>{c.tr(p["cat"])}</span></div></a>')
    return '<div class="wgrid">' + "".join(out) + "</div>"

def hero(c):
    imgs = "".join(f'<img class="hm{" on" if i == 0 else ""}" src="{c.a("img/" + HERO_IMG[p["slug"]] + ".webp")}" alt="" {wh(HERO_IMG[p["slug"]])}{"" if i == 0 else " loading=lazy"}>' for i, p in enumerate(PROJECTS))
    srcs = ",".join(HERO_IMG[p["slug"]] + ".webp" for p in PROJECTS)
    idx = "".join(f'<li><a href="{c.href("work/" + p["slug"])}" data-i="{i}"{" class=on" if i == 0 else ""}><span class="nm">{p["name"]}</span><span class="ct">{c.tr(p["cat"])}</span></a></li>' for i, p in enumerate(PROJECTS))
    return (f'<section class="hero" id="hero"><div class="hero-media"><div class="hm-wrap">{imgs}</div><canvas id="gl" aria-hidden="true" data-base="{c.a("img")}/" data-src="{srcs}"></canvas></div>'
            f'<div class="hero-copy"><h1 class="hero-h">{c.t("h1")}</h1><p class="hero-sub">{c.t("sub")}</p>'
            f'<ol class="hidx" aria-label="{x(c, "selected")}">{idx}</ol></div></section>')

FILM_N = len(list((ROOT / "assets/film").glob("f*.jpg")))
FILM_CH = [
    (.15, .29, L5("Ideas, drawn by hand.", "Ideias desenhadas à mão.", "Ideas dibujadas a mano.", "Des idées dessinées à la main.", "Idee disegnate a mano."), None),
    (.34, .56, L5("Shaped into an identity.", "Transformadas numa identidade.", "Convertidas en una identidad.", "Transformées en identité.", "Trasformate in un’identità."), None),
    (.62, .84, L5("Made real, down to the details.", "Tornadas reais, até ao detalhe.", "Hechas realidad, hasta el detalle.", "Rendues réelles, jusqu’au détail.", "Rese reali, fino al dettaglio."), None),
    (.89, 1.01, L5("A brand people remember.", "Uma marca que fica na memória.", "Una marca que se recuerda.", "Une marque dont on se souvient.", "Un marchio che si ricorda."), "work"),
]
def film(c):
    caps = f'<div class="fcap fintro" data-a="-1" data-b=".08"><h1 class="hero-h">{c.t("h1")}</h1><p class="hero-sub">{c.t("sub")}</p></div>'
    for a0, b0, line, link in FILM_CH:
        go = f'<a class="go" href="{c.href(link)}">{c.t("cta_work")}</a>' if link else ""
        caps += f'<div class="fcap fline" data-a="{a0}" data-b="{b0}"><p class="nm">{c.tr(line)}</p>{go}</div>'
    return (f'<section class="film" id="film" data-n="{FILM_N}" data-base="{c.a("film")}/" data-base-m="{c.a("film-m")}/"><div class="film-stick">'
            f'<img class="film-poster" src="{c.a("film/f0000.jpg")}" alt="" width="1280" height="720"><canvas id="filmc" aria-hidden="true"></canvas>'
            f'<div class="film-ui">{caps}</div><div class="film-bar" aria-hidden="true"><i></i></div><span class="film-hint">{c.t("scroll")}</span></div></section>')

def statement(c):
    return (f'<section class="stmt"><div class="g"><p class="big">{c.t("st_p1")}</p>'
            f'<div class="stmt-side"><p>{c.t("st_p2")}</p>{ctas(c, ("", "cta_proposal", c.href("contact"), True), ("", "cta_work", c.href("work"), False))}</div></div></section>')

def work_section(c, head_tag="h2"):
    return (f'<section class="work" id="work"><div class="g shead"><{head_tag}>{c.t("work_h")}</{head_tag}><a class="ulink" href="{c.href("work")}">{c.t("all_work")}</a></div>'
            f'<div class="g">{work_grid(c)}</div></section>')

def work_full(c):
    cards = ""
    ar = lambda p: (lambda w, h: w / h)(*IMG_AR.get(HERO_IMG[p["slug"]], (1600, 1066)))
    for i, p in enumerate(PROJECTS, 1):
        img = HERO_IMG[p["slug"]]
        j = (i - 1) // 2 * 2  # the two projects that share a column
        pair = PROJECTS[j:j + 2]
        r = sum(ar(q) for q in pair) / len(pair)
        cards += (f'<a class="hcard" href="{c.href("work/" + p["slug"])}" style="--r:{r:.3f}" data-cursor>'
                  f'<div class="hc-img"><img src="{c.a("img/" + img + ".webp")}" alt="{H.escape(p["name"])}" {wh(img)} loading="lazy"></div>'
                  f'<div class="hc-meta"><span class="hc-n">{i:02d}</span><h3>{p["name"]}</h3><span class="ct">{c.tr(p["cat"])}</span></div></a>')
    cols = [sum(ar(q) for q in PROJECTS[k:k + 2]) / len(PROJECTS[k:k + 2]) for k in range(0, len(PROJECTS), 2)]
    tstyle = f'--cols:{" ".join(f"{v:.3f}fr" for v in cols)};--sum:{sum(cols):.3f};--n:{len(cols)}'
    return (f'<section class="work-full" id="work"><div class="g shead"><h2>{c.t("work_h")}</h2><a class="ulink" href="{c.href("work")}">{c.t("all_work")}</a></div>'
            f'<div class="hs"><div class="hs-stick"><div class="hs-track" style="{tstyle}">{cards}</div>'
            f'<div class="g hs-foot"><span class="hs-bar"><i></i></span></div></div></div></section>')

def web_block(c):
    feats = "".join(f"<li>{c.tr(f)}</li>" for f in S["web_feats"])
    sites = [("macaffe-web-1", "macaffe.it", "MACaffè"), ("esc-web-2", "espinhosurfinncompany.pt", "Espinho Surfinn Company"), ("macaffe-web-2", "macaffe.it/ordini", "MACaffè")]
    frames = "".join(f'<figure class="bw" style="--i:{i}"><div class="bw-bar"><i></i><i></i><i></i><span>{u}</span></div><img src="{c.a("img/" + s + ".webp")}" alt="{H.escape(n)} website" {wh(s)} loading="lazy"></figure>' for i, (s, u, n) in enumerate(sites))
    return (f'<section class="webs dark"><div class="g"><div class="webs-copy"><h2>{c.t("web_h")}</h2><p class="lead">{c.t("web_p")}</p><ul class="feats">{feats}</ul>'
            + ctas(c, ("", "cta_proposal", c.href("contact"), False)) + f'</div><div class="bws">{frames}</div></div></section>')

def services_block(c, show_head=True):
    rows = "".join(f'<div class="svc"><h3>{c.tr(n)}</h3><div class="svc-b"><p>{c.tr(d)}</p><ul>{"".join(f"<li>{c.tr(i)}</li>" for i in items)}</ul></div></div>' for n, d, items in SERVICES)
    fig = f'<figure class="svc-fig"><img src="{c.a("img/lkba-papelaria.webp")}" alt="LKBA stationery" {wh("lkba-papelaria")} loading="lazy"></figure>'
    hd = (f'<div class="side"><div class="svc-side">' + (f'<h2>{c.t("serv_h")}</h2>' if show_head else '') + f'<p class="lead">{c.t("serv_note")}</p>{fig}</div></div>')
    return f'<section class="svcs-sec"><div class="g split">{hd}<div class="main"><div class="svcs">{rows}</div>{ctas(c, ("", "cta_proposal", c.href("contact"), True))}</div></div></section>'

def quotes_block(c, only=None):
    qs = list(enumerate(TESTIMONIALS)) if only is None else [(only, TESTIMONIALS[only])]
    bodies = "".join(f'<blockquote class="q{" on" if j == 0 else ""}" id="q{k}" {"" if j == 0 else "hidden"}><p>{c.tr(q)}</p><cite>{n}, <a href="{c.href("work/" + slug)}">{b}</a></cite></blockquote>' for j, (k, (n, b, slug, q)) in enumerate(qs))
    tabs = "" if len(qs) < 2 else '<div class="qtabs" role="group">' + "".join(f'<button type="button" data-q="q{k}" aria-pressed="{"true" if j == 0 else "false"}">{b}</button>' for j, (k, (n, b, slug, q)) in enumerate(qs)) + "</div>"
    return f'<section class="quotes"><div class="g"><div class="qwrap">{bodies}{tabs}</div></div></section>'

def checkup_band(c):
    steps = "".join(f"<li>{c.tr(s)}</li>" for s in S["ck_steps"])
    return (f'<section class="band"><div class="g split"><div class="side"><h2>{c.t("ck_h")}</h2></div><div class="main"><p class="lead">{c.t("ck_p")}</p>'
            f'<ol class="steps">{steps}</ol><p class="note">{c.t("ck_spots")}</p>{ctas(c, ("", "ck_cta", c.href("check-up"), True))}</div></div></section>')

def faq_block(c):
    items = "".join(f'<details><summary>{c.tr(q)}</summary><p>{c.tr(a)}</p></details>' for q, a in FAQ)
    return f'<section class="faq-sec"><div class="g split"><div class="side"><h2>{c.t("faq_h")}</h2></div><div class="main faq">{items}</div></div></section>'

def contact_band(c):
    return (f'<section class="cband dark"><div class="g"><h2 class="huge">{c.t("contact_h")}</h2>'
            f'<div class="cband-row"><div class="mail"><span class="sel">{EMAIL}</span><button type="button" class="copy" data-copy="{EMAIL}">{x(c, "copy")}</button></div>'
            + ctas(c, ("", "cta_start", c.href("contact"), False), ("", "cta_call", CAL, False)) + '</div></div></section>')

def pintro(c, h1, lead="", extra=""):
    return f'<section class="pintro"><div class="g"><h1>{h1}</h1>{f"<p class=lead>{lead}</p>" if lead else ""}{extra}</div></section>'

def TEL(c, i):
    dflt = {"en": "PT", "pt": "PT", "es": "ES", "fr": "FR", "it": "IT"}[c.lang]
    return (f'<label for="{i}">{c.t("f_phone")} *</label><div class="tel" data-tel data-default="{dflt}"><button type="button" class="cc" aria-haspopup="listbox" aria-expanded="false">+</button>'
            f'<input type="hidden" id="{i}-cc"><input id="{i}" type="tel" required inputmode="tel" autocomplete="tel-national" placeholder="{c.t("f_phone_ph")}"></div>')

def consent(c):
    priv = f'<a href="{c.href("privacy")}">{c.t("priv_link")}</a>'
    terms = f'<a href="{c.href("terms")}">{c.t("terms_link")}</a>'
    legal = c.t("f_legal").replace("{priv}", priv).replace("{terms}", terms)
    return (f'<label class="check full"><input type="checkbox" required data-consent="legal"><span>{legal}</span></label>'
            f'<label class="check full"><input type="checkbox" data-consent="marketing"><span>{c.t("f_mkt")}</span></label>')

def opts(c, items):
    return "".join(f"<option>{c.tr(x_)}</option>" for x_ in items)

def form_contact(c):
    return (f'<form class="cform" data-form="contact" data-title="{H.escape(c.t("f_ok_t"))}" data-contact="{H.escape(c.t("f_ok"))}" novalidate>'
            f'<div class="field"><label for="c-name">{c.t("f_name")} *</label><input id="c-name" required autocomplete="name"></div>'
            f'<div class="field"><label for="c-mail">{c.t("f_email")} *</label><input id="c-mail" type="email" required autocomplete="email"></div>'
            f'<div class="field">{TEL(c, "c-tel")}</div>'
            f'<div class="field"><label for="c-biz">{c.t("f_business")}</label><input id="c-biz" autocomplete="organization"></div>'
            f'<div class="field"><label for="c-links">{c.t("f_links")}</label><input id="c-links"></div>'
            f'<div class="field"><label for="c-city">{c.t("f_city")}</label><input id="c-city"></div>'
            f'<div class="field"><label for="c-serv">{c.t("f_service")} *</label><select id="c-serv" required><option value="">{c.t("f_choose")}</option>{opts(c, S["f_services"])}</select></div>'
            f'<div class="field"><label for="c-budget">{c.t("f_budget")}</label><select id="c-budget"><option value="">{c.t("f_choose")}</option>{opts(c, S["f_budgets"])}</select></div>'
            f'<div class="field full"><label for="c-timing">{c.t("f_timing")}</label><select id="c-timing"><option value="">{c.t("f_choose")}</option>{opts(c, S["f_timings"])}</select></div>'
            f'<div class="field full"><label for="c-msg">{c.t("f_msg")} *</label><textarea id="c-msg" required></textarea></div>'
            + consent(c) +
            f'<div class="full"><button class="btn btn-d" type="submit">{c.t("f_send")}</button></div></form>')

def form_checkup(c):
    return (f'<form class="cform" data-form="checkup" data-title="{H.escape(c.t("f_ok_t"))}" data-contact="{H.escape(c.t("f_ck_ok"))}" novalidate>'
            f'<div class="field"><label for="k-name">{c.t("f_name")} *</label><input id="k-name" required autocomplete="name"></div>'
            f'<div class="field"><label for="k-mail">{c.t("f_email")} *</label><input id="k-mail" type="email" required autocomplete="email"></div>'
            f'<div class="field"><label for="k-biz">{c.t("f_business")} *</label><input id="k-biz" required autocomplete="organization"></div>'
            f'<div class="field">{TEL(c, "k-tel")}</div>'
            f'<div class="field"><label for="k-links">{c.t("f_links")} *</label><input id="k-links" required></div>'
            f'<div class="field"><label for="k-city">{c.t("f_city")}</label><input id="k-city"></div>'
            f'<div class="field full"><label for="k-msg">{c.t("f_ck_msg")}</label><textarea id="k-msg"></textarea></div>'
            + consent(c) +
            f'<div class="full"><button class="btn btn-d" type="submit">{c.t("f_ck_send")}</button></div></form>')

# ------------------------------------------------------------------ pages
def page_index(c):
    return film(c) + statement(c) + work_full(c) + web_block(c) + services_block(c) + quotes_block(c) + checkup_band(c) + faq_block(c) + contact_band(c)

WORK_ROWS = [("macaffe", "espinho-surfinn"), ("gemelle", "style-vanessa-bresciani"), ("cafe-con-ron", "minuit")]

def work_index(c):
    by = {p["slug"]: p for p in PROJECTS}
    n = 0; rows = ""
    for row in WORK_ROWS:
        cards = ""
        for slug in row:
            p = by[slug]; n += 1
            img = HERO_IMG[slug]; w, h = IMG_AR.get(img, (1600, 1066)); r = w / h
            made = " · ".join(c.tr(p["made"]).split(" · ")[:3])
            cards += (f'<a class="wx" href="{c.href("work/" + slug)}" style="--r:{r:.4f}" data-cursor>'
                      f'<div class="wx-img rx"><img src="{c.a("img/" + img + ".webp")}" alt="{H.escape(p["name"])}" {wh(img)} loading="lazy"></div>'
                      f'<div class="wx-cap"><span class="wx-n">{n:02d}</span><div class="wx-t"><h3>{p["name"]}</h3><p>{made}</p></div><span class="wx-c">{c.tr(p["cat"])}</span></div></a>')
        rows += f'<div class="wx-row">{cards}</div>'
    return f'<div class="wx-grid">{rows}</div>'

def page_work(c):
    count = {"en": "projects", "pt": "projetos", "es": "proyectos", "fr": "projets", "it": "progetti"}[c.lang]
    head = (f'<section class="wx-head"><div class="g"><h1>{c.t("work_h")}</h1>'
            f'<div class="wx-sub"><p class="lead">{c.t("sub")}</p><span class="wx-count">{len(PROJECTS):02d} {count}</span></div></div></section>')
    return head + f'<section class="work wx-sec"><div class="g">{work_index(c)}</div></section>' + contact_band(c)

def page_project(c, i):
    p = PROJECTS[i]; nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    visit = f'<a class="ulink light" href="{p["url"]}" target="_blank" rel="noopener">{c.t("visit")} ↗</a>' if p["url"] else ""
    rows = "".join(f'<div class="fact{" made" if k == "made" else ""}"><h4>{c.t("p_" + k)}</h4><p>{c.tr(p[k])}</p></div>' for k in ("client", "challenge", "approach", "result", "made"))
    gal = ""
    for sec in p["sections"]:
        img, t, d = sec[0], sec[1], sec[2]
        extra = sec[3] if len(sec) > 3 else None
        alt = H.escape(p["name"] + ", " + c.tr(t).lower())
        imgs = f'<div class="fig rx"><img src="{c.a("img/" + img + ".webp")}" alt="{alt}" {wh(img)} loading="lazy"></div>'
        if extra:
            imgs += f'<div class="fig rx"><img src="{c.a("img/" + extra + ".webp")}" alt="{alt}" {wh(extra)} loading="lazy"></div>'
        gal += f'<div class="gal"><div class="gcap"><h3>{c.tr(t)}</h3><p>{c.tr(d)}</p></div><div class="gimgs">{imgs}</div></div>'
    gal_sec = f'<section class="gallery"><div class="g">{gal}</div></section>' if gal else ""
    q = quotes_block(c, p["quote"]) if p["quote"] is not None else ""
    himg = HERO_IMG[p["slug"]]
    nimg = HERO_IMG[nxt["slug"]]
    return (f'<section class="phero"><div class="phero-img"><img src="{c.a("img/" + himg + ".webp")}" alt="{H.escape(p["name"])}" {wh(himg)}></div>'
            f'<div class="phero-copy g"><nav class="crumb" aria-label="Breadcrumb"><a href="{c.href("work")}">{c.t("nav_work")}</a> / {p["name"]}</nav>'
            f'<h1>{p["name"]}</h1><div class="phero-meta"><p>{c.tr(p["meta"])}</p>{visit}</div></div></section>'
            f'<section class="facts-sec"><div class="g"><div class="facts">{rows}</div></div></section>' + gal_sec + q +
            f'<section class="pwant"><div class="g split"><div class="side"><h2>{c.t("p_want")}</h2></div><div class="main">{ctas(c, ("", "cta_start", c.href("contact"), True), ("", "cta_call", CAL, False))}</div></div></section>'
            f'<a class="next" href="{c.href("work/" + nxt["slug"])}" data-cursor><div class="next-img"><img src="{c.a("img/" + nimg + ".webp")}" alt="" {wh(nimg)} loading="lazy"></div>'
            f'<div class="next-copy g"><span>{c.t("p_next")}</span><h2>{nxt["name"]}</h2></div></a>')

def page_services(c):
    return pintro(c, c.t("serv_h")) + services_block(c, False) + web_block(c) + checkup_band(c) + faq_block(c) + contact_band(c)

def page_studio(c):
    pil = "".join(f'<li><h3>{c.tr(n)}</h3><p>{c.tr(d)}</p></li>' for n, d in S["st_pillars"])
    return (pintro(c, c.t("st_h"))
            + f'<section class="stmt" style="padding-top:0"><div class="g"><p class="big">{c.t("st_p1")}</p><div class="stmt-side"><p>{c.t("st_p2")}</p><p class="note">{c.t("st_where")}</p></div></div></section>'
            f'<section class="pillars-sec"><div class="g split"><div class="side"><h2>{c.t("st_pillars_h")}</h2></div><div class="main"><ol class="pillars">{pil}</ol></div></div></section>'
            + quotes_block(c) + contact_band(c))

def page_checkup(c):
    steps = "".join(f"<li>{c.tr(s)}</li>" for s in S["ck_steps"])
    return (f'<section class="pintro formpage"><div class="g split"><div class="side"><h1>{c.t("ck_h")}</h1><p class="lead">{c.t("ck_p")}</p>'
            f'<h4 class="mini">{x(c, "how")}</h4><ol class="steps">{steps}</ol><p class="note">{c.t("ck_spots")}</p></div><div class="main">{form_checkup(c)}</div></div></section>')

def page_contact(c):
    return (f'<section class="pintro formpage"><div class="g split"><div class="side"><h1>{c.t("contact_h")}</h1><p class="lead">{c.t("contact_lead")}</p>'
            f'<div class="talk"><h3>{c.t("talk_h")}</h3><p>{c.t("talk_p")}</p>{ctas(c, ("", "cta_call", CAL, False))}<p class="sel mailline">{EMAIL}</p></div></div>'
            f'<div class="main">{form_contact(c)}</div></div></section>')

def page_legal(c, key):
    d = LEGAL[key]; body = ""
    for h, items in d["secs"]:
        body += f"<h2>{c.tr(h)}</h2>"
        for it in items:
            txt = c.tr(it)
            if txt == "{cookiebtn}":
                body += f'<p><button type="button" class="btn btn-s" data-cookie-open>{c.t("cookie_settings")}</button></p>'
            elif txt == "{livro}":
                body += f'<p><a href="{LIVRO}" target="_blank" rel="noopener">Livro de Reclamações Eletrónico</a></p>'
            elif txt.startswith("•"):
                body += f"<ul><li>{txt[1:]}</li></ul>"
            else:
                body += f"<p>{txt}</p>"
    body = body.replace("</ul><ul>", "")
    return (pintro(c, c.tr(d["title"]), c.tr(d["intro"]))
            + f'<section style="padding-top:0"><div class="g"><article class="legaltext">{body}<p class="upd">{c.t("updated")}</p></article></div></section>')

def page_404(c):
    return pintro(c, c.t("nf_h"), c.t("nf_p"), f'<div class="ctas"><a class="btn btn-d" href="/">{c.t("back_home")}</a><a class="btn" href="/pt">Português</a><a class="btn" href="/it">Italiano</a></div>')

def desc_of(c, page):
    return c.t("sub") + " " + c.t("about_line")

def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    count = 0
    for lang in LANGS:
        pages = [("index", page_index, lambda c: "LKBA — " + c.t("h1")),
                 ("work", page_work, lambda c: c.t("nav_work") + " · LKBA"),
                 ("services", page_services, lambda c: c.t("nav_services") + " · LKBA"),
                 ("studio", page_studio, lambda c: c.t("nav_studio") + " · LKBA"),
                 ("check-up", page_checkup, lambda c: c.t("nav_checkup") + " · LKBA"),
                 ("contact", page_contact, lambda c: c.t("nav_contact") + " · LKBA"),
                 ("privacy", lambda c: page_legal(c, "privacy"), lambda c: c.tr(LEGAL["privacy"]["title"]) + " · LKBA"),
                 ("cookies", lambda c: page_legal(c, "cookies"), lambda c: c.tr(LEGAL["cookies"]["title"]) + " · LKBA"),
                 ("terms", lambda c: page_legal(c, "terms"), lambda c: c.tr(LEGAL["terms"]["title"]) + " · LKBA"),
                 ("legal-notice", lambda c: page_legal(c, "legal"), lambda c: c.tr(LEGAL["legal"]["title"]) + " · LKBA")]
        for i, p in enumerate(PROJECTS):
            pages.append(("work/" + p["slug"], (lambda i: lambda c: page_project(c, i))(i), (lambda p: lambda c: p["name"] + " — " + c.tr(p["meta"]) + " · LKBA")(p)))
        if lang == "en":
            pages.append(("404", page_404, lambda c: "404 · LKBA"))
        for page, fn, title in pages:
            c = Ctx(lang, page)
            img = "og.jpg"
            if page.startswith("work/"):
                img = next(p["card"] for p in PROJECTS if "work/" + p["slug"] == page) + "-sm.webp"
            dark = page == "index" or page.startswith("work/")
            html = head(c, title(c), desc_of(c, page), img, dark) + header(c) + fn(c) + footer(c)
            f = OUT / file_of(lang, page)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(html)
            count += 1
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    for old in ("hero3d.js",):
        (OUT / "assets" / old).unlink(missing_ok=True)
    if PROD:
        urls = []
        for lang in LANGS:
            for page in ["index", "work", "services", "studio", "check-up", "contact", "privacy", "cookies", "terms", "legal-notice"] + ["work/" + p["slug"] for p in PROJECTS]:
                alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE}{url_of(l, page)}"/>' for l in LANGS)
                urls.append(f"<url><loc>{SITE}{url_of(lang, page)}</loc>{alts}</url>")
        (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(urls) + "</urlset>\n")
        for fn in ("robots.txt", "sitemap.xml"):
            if (ROOT / fn).exists():
                shutil.copy(ROOT / fn, OUT / fn)
    print(count, "pages ->", OUT)

if __name__ == "__main__":
    build()
