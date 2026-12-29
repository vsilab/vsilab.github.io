import re
#!/usr/bin/env python3
"""Builds the VSI Lab website from the YAML files in _data/ into _site/.

You normally never run this yourself: GitHub runs it on every commit
(.github/workflows/deploy.yml) and commits the updated pages. To preview on your own computer:

    pip install pyyaml
    python3 _build/build.py --in-place   # then open index.html
"""
import html, json, os, shutil, sys
import yaml

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(ROOT, '_site')
e = lambda s: html.escape(str(s), quote=True)

def load(name):
    with open(os.path.join(ROOT, '_data', name + '.yml'), encoding='utf-8') as f:
        return yaml.safe_load(f)

SITE, PEOPLE = load('site'), load('people')
PUBS = load('publications')   # status: to-appear (accepted, not yet published) shows ', to appear' after the venue
RESEARCH, SERVICE, TEACH = load('research'), load('service'), load('teaching')
BY_TITLE = {p['title'].strip(): p for p in PUBS}
OWNER = 'Eungjoo Lee'

NAV = [('index', 'Home'), ('research', 'Research'), ('people', 'Team'), ('publications', 'Publications'),
       ('teaching', 'Teaching'), ('resources', 'Resources')]
PUB_SECTIONS = [('journal', 'Journal Articles'), ('conference', 'Conference Papers'), ('chapter', 'Book Chapters'),
                ('workshop', 'Workshop Papers'), ('abstract', 'Abstracts'), ('report', 'Technical Reports')]
CHIP_LABEL = {'chapter': 'Chapters', 'journal': 'Journals', 'conference': 'Conferences', 'workshop': 'Workshops',
              'abstract': 'Abstracts', 'report': 'Reports'}   # short filter labels so the row fits on one line
ROLES = [('phd', 'Ph.D. Students'), ('ms', 'M.S. Students'), ('postbac', 'Post-Baccalaureate Researchers'),
         ('undergrad', 'Undergraduate Researchers'), ('collaborator', 'Affiliated Collaborators')]
ALUMNI_GROUPS = [('phd', 'Ph.D.'), ('ms', 'M.S.'), ('undergrad', 'Undergraduate'), ('visitor', 'Visitors')]

MODE = 'site'

# ───────────────────────── helpers ─────────────────────────
def _build_id():
    """Short hash of everything the pages are made from. Links between pages carry it (?v=...), so after an update a
    browser fetches the new page instead of showing a copy it kept from before (GitHub Pages lets pages be cached)."""
    import glob, hashlib
    h = hashlib.sha1()
    for f in sorted(glob.glob(os.path.join(ROOT, '_data', '*.yml'))) + [os.path.abspath(__file__)] + \
             [os.path.join(ROOT, 'assets', n) for n in ('style.css', 'site.js')]:
        with open(f, 'rb') as fh: h.update(fh.read())
    return h.hexdigest()[:7]
BUILD = _build_id()

def href(page, anchor=''):
    if MODE == 'preview':
        return '#' + (anchor or ('top' if page == 'index' else page))
    return ('index.html' if page == 'index' else page + '.html') + f'?v={BUILD}' + ('#' + anchor if anchor else '')

def ext(url, text):
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{text}</a>'

def section(title, body, sid='', cls=''):
    i = f' id="{sid}"' if sid else ''
    c = f' {cls}' if cls else ''
    return f'<section class="sec{c}"{i}><h2 class="sec-title">{title}</h2><div class="sec-body">{body}</div></section>'

def page_head(title, text, aside=''):
    return f'<section class="page-head"><h1>{title}</h1><p>{text}</p>' + (f'<p class="page-aside">{aside}</p>' if aside else '') + '</section>'

def to_appear(p):
    """', to appear' after the venue of a paper accepted but not yet published (status: to-appear), in plain type."""
    return ', to appear' if p.get('status') == 'to-appear' else ''

def venue_year(p):
    return f'{e(p["venue"])}, {e(p["year"])}{to_appear(p)}'

def pub_links(p):
    out = []
    if p.get('url'):
        out.append(ext(p['url'], 'Preprint' if 'arxiv.org' in p['url'] else 'Presentation' if '//spie.org/' in p['url'] else 'Paper'))
    if p.get('code'):
        out.append(ext(p['code'], 'Code'))
    if p.get('project'):
        out.append(ext(p['project'], 'Project page'))
    return out

def short_authors(a):
    """Every author is listed by name. Consortium papers and papers with dozens of authors keep the short form
    written in the data ("A, B, et al., including Eungjoo Lee" or "X Consortium, including Eungjoo Lee")."""
    if ', including ' in a:
        head = a.split(', including ')[0]
        return f'{head.split(",")[0].strip()} et al., including {OWNER}' if 'et al' in head else a
    return a


def names_html(t):
    """Author text as HTML: each name on one line (no break inside a name, not even at a hyphen; lines break only
    after a comma), the lab's own name in bold."""
    out = []
    for x in t.split(', '):
        h = e(x).replace(e(OWNER), f'<b>{e(OWNER)}</b>')
        out.append(f'<span class="nw">{h}</span>' if x.strip() else h)
    return ', '.join(out)

def pub_item(p):
    title = ext(p['url'], e(p['title'])) if p.get('url') else e(p['title'])
    short = short_authors(p['authors'])
    note_txt = p.get('note') or ''
    eq = ''
    if 'equal' in note_txt.lower():   # always "A and B (equal contribution), C, ..." right after the co-first authors
        n = [x.strip() for x in p['authors'].split(',')]
        rest = 'et al.' if short != p['authors'] else ', '.join(n[2:])
        short = f'{n[0]} and {n[1]}'
        eq, note_txt = (', ' + rest) if rest else '', ''
        authors = names_html(short) + ' <span class="pub-note">(equal contribution)</span>' + names_html(eq)
    else:
        authors = names_html(short)
    note = f' <span class="pub-note">({e(note_txt)})</span>' if note_txt else ''
    links = pub_links(p)
    srch = e(' '.join(str(p.get(k, '')) for k in ('title', 'authors', 'venue', 'year')).lower())
    return (f'<li class="pub" data-search="{srch}"><span class="pub-year">{e(p["year"])}</span>'
            f'<div class="pub-body"><p class="pub-title">{title}</p><p class="pub-meta">{authors}{note}</p>'
            f'<p class="pub-meta"><i>{e(p["venue"])}</i>{to_appear(p)}</p>'
            + (f'<p class="pub-links">{"".join(links)}</p>' if links else '') + '</div></li>')

def keep(t):
    """Escaped text in which a hyphenated word (sit-to-stand, leave-one-subject-out) never breaks at its hyphens."""
    return re.sub(r'(?<![\w-])([\w.%’]+(?:-[\w.%’]+)+)', r'<span class="nw">\1</span>', e(t))

def works(d):
    """Every line of work in a direction, as a list in the manner of a museum programme: one row each,
    the picture on the left and, on the right, its title, two sentences on what the work is, and a line
    on what the picture shows. Each picture has a version drawn for the dark page, chosen by the browser."""
    ws = d.get('works')
    if not ws: return ''
    rows = ''
    first = d is RESEARCH["directions"][0]
    sizes = '(max-width: 760px) calc(100vw - 36px), (max-width: 1180px) 42vw, 380px'   # the picture's shown width
    def srcset(path):
        small = path.replace('.webp', '-600.webp')
        both = os.path.exists(os.path.join(ROOT, 'assets', small))
        return (f'assets/{e(small)}?v={ver(small)} 600w, assets/{e(path)}?v={ver(path)} 1200w') if both else f'assets/{e(path)}?v={ver(path)}'
    for k, x in enumerate(ws):
        src = f'research/works/{x["image"]}'
        dark = src.replace('.webp', '-dark.webp')
        # the first picture is on screen when the page opens on any device: fetched first, not lazily
        load = ' fetchpriority="high"' if first and k == 0 else ' loading="lazy"'
        alt = x['label'] + (f': {x["note"]}' if x.get('note') else '')
        w, h = 1200, 900
        img = (f'<img src="assets/{e(src)}?v={ver(src)}" srcset="{srcset(src)}" sizes="{sizes}" width="{w}" height="{h}" '
               f'alt="{e(alt)}"{load} decoding="async">')
        if os.path.exists(os.path.join(ROOT, 'assets', dark)):
            img = f'<picture><source media="(prefers-color-scheme: dark)" srcset="{srcset(dark)}" sizes="{sizes}">{img}</picture>'
        kind = 'Illustrative example' if x.get('illustrative') else 'Figure'
        note = f'<p class="wl-note"><span class="wl-k">{kind}</span>{keep(x["note"])}</p>' if x.get('note') else ''
        # a published paper: its venue and year as on the Publications page, then the verified links (Paper, Code, ...)
        pub = ''
        if x.get('paper'):
            for t in ([x['paper']] if isinstance(x['paper'], str) else x['paper']):
                p = BY_TITLE[t.strip()]
                pub += f'<p class="wl-pub"><i>{e(p["venue"])}, {e(p["year"])}</i>{to_appear(p)}</p>'
        if x.get('links'):
            pub += '<p class="pub-links">' + ''.join(ext(u, e(t)) for t, u in x['links']) + '</p>'
        rows += (f'<li{" class=\"wl-lead\"" if x.get("lead") else ""}><div class="wl-pic">{img}</div><div class="wl-text"><h3 class="wl-title">{e(x["label"])}</h3>'
                 f'<p class="wl-about">{keep(x.get("about", ""))}</p>{pub}{note}</div></li>')
    return f'<ol class="wl">{rows}</ol>'


def tiles(d):
    """An index of the direction's other lines of work: same-size pictures, a label and one line each.
    Each picture opens the full overview figure it was taken from."""
    ts = d.get('tiles')
    if not ts: return ''
    full = f'assets/figures/{e(d["figure"])}?v={ver("figures/" + d["figure"])}' if d.get('figure') else ''
    cells = ''
    for x in ts:
        img = f'<img src="assets/{e(x["image"])}?v={ver(x["image"])}" alt="" loading="lazy" decoding="async">'
        if full:
            img = f'<a class="tile-open" href="{full}" target="_blank" rel="noopener" aria-label="Open the full figure">{img}</a>'
        cells += f'<figure>{img}<figcaption><span>{e(x["label"])}</span>{e(x.get("note", ""))}</figcaption></figure>'
    return f'<div class="tiles">{cells}</div>'


def plate(d):
    """One restrained picture per direction: a few real images on a named grid, each with a short label."""
    pl = d.get('plate')
    if not pl: return figure(d)
    cells = ''.join(f'<figure><img src="assets/{e(it["image"])}?v={ver(it["image"])}" alt="{e(it["label"])}" loading="lazy" decoding="async">'
                    f'<figcaption>{e(it["label"])}</figcaption></figure>' for it in pl['items'])
    return f'<div class="plate plate-{e(pl["layout"])}">{cells}</div>'


def figure(d):
    """Overview illustration for a research direction. A missing file shows a blank panel instead of a broken image."""
    f = d.get('figure') or ''
    if os.path.exists(os.path.join(ROOT, 'assets', 'figures', f)):
        img = (f'<a class="fig-open" href="assets/figures/{e(f)}?v={ver("figures/" + f)}" target="_blank" rel="noopener" aria-label="Open the figure at full size">'
               f'<img src="assets/figures/{e(f)}?v={ver("figures/" + f)}" alt="{e(d.get("figure_alt", d["title"]))}" loading="lazy" decoding="async" '
               f'onerror="vsiFigError(this)"></a>')
        cls = ''
    else:
        img, cls = '', ' is-empty'
    return f'<figure class="fig{cls}"><div class="fig-mat">{img}<span class="fig-empty" aria-hidden="true"></span></div></figure>'


# per-photo framing (zoom and anchor) so heads appear at one size with the eyes at one height; written by
# _build/portraits/frame.py. A photo without an entry is shown as it is.
try:
    FRAMING = json.load(open(os.path.join(ROOT, '_data', 'portrait-framing.json')))
except (OSError, ValueError):
    FRAMING = {}

def photo(file, name, cls='portrait'):
    if file:
        f = FRAMING.get(file) if cls == 'portrait' else None
        st = f' style="--s:{f["s"]};--px:{f["px"]}%;--py:{f["py"]}%"' if f else ''
        return f'<div class="{cls}"><img src="assets/people/{e(file)}" alt="{e(name)}" loading="lazy" decoding="async"{st}></div>'
    ini = ''.join(w[0] for w in name.replace(',', '').split()[:2])
    return f'<div class="{cls} ph"><span>{e(ini)}</span></div>'

def brand_lines():
    """Full lab name, always. Two spans so narrow screens can set it on two lines."""
    words = SITE['lab_name'].split(' ')
    cut = words.index('and') + 1 if 'and' in words else len(words) // 2
    return (f'<span class="bn-1">{e(" ".join(words[:cut]))}</span> '
            f'<span class="bn-2">{e(" ".join(words[cut:]))}</span>')

def header(active):
    def item(k, n):
        a = f'<a href="{href(k)}" data-nav="{k}"{" aria-current=\"page\"" if k == active else ""}>{e(n)}</a>'
        return a
    items = ''.join(item(k, n) for k, n in NAV)
    return (f'<header class="masthead"><div class="masthead-in">'
            # the lab's name as a wordmark, the university beneath it (the VSI mark closes the page in the footer; the seal signs the PI)
            f'<a class="brand" href="{href("index")}"><span class="brand-name">{brand_lines()}</span> <span class="brand-univ">{e(SITE["university"])}</span></a>'
            f'<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>'
            f'<nav id="nav" class="nav" aria-label="Main">{items}</nav></div></header>')

def footer():
    """Centered footer: the VSI mark, then lab name, affiliation, address, contact. Profile links live in the PI section."""
    addr = ', '.join(f'<span class="nw">{e(x)}</span>' for x in SITE['address'])
    return (f'<footer class="foot"><div class="foot-in">'
            f'<span class="mark foot-mark" aria-hidden="true"></span>'
            f'<p class="foot-name">{e(SITE["lab_name"])}</p>'
            f'<p><span class="nw">School of Electrical, Computing, and Software Engineering</span>, <span class="nw">University of Arizona</span></p>'
            f'<p>{addr}</p>'
            # the PI's name seal (이응주) closes his contact line, small, like a signature
            f'<p class="foot-contact"><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a><span>{e(SITE["phone"])}</span>'
            f'<span class="seal foot-seal" role="img" aria-label="이응주" style="-webkit-mask-image:url(assets/seal.svg?v={ver("seal.svg")});mask-image:url(assets/seal.svg?v={ver("seal.svg")})"></span></p>'
            f'<p class="foot-copy"><span class="nw">© 2026 {e(SITE["lab_name"])},</span> <span class="nw">University of Arizona</span></p>'
            f'</div></footer>')

# ───────────────────────── pages ─────────────────────────
def pi_block():
    pi = SITE['pi']
    links = [ext(pi['scholar'], 'Google Scholar'), ext(pi['orcid'], 'ORCID'), f'<a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>']
    if pi.get('cv'):
        links.insert(0, ext(pi['cv'], 'Curriculum vitae'))
    return (f'<div class="pi"><div class="pi-text"><h2 class="pi-name">{e(pi["name"])}</h2>'
            f'<p class="pi-roles">{"".join(f'<span>{e(t)}</span>' for t in pi["titles"])}</p>'
            + f'<p class="pi-links">{"".join(links)}</p>'
            + ''.join(f'<p>{e(b.strip())}</p>' for b in pi['bio'])
            + f'</div>{photo(pi["photo"], pi["name"], "pi-photo portrait")}</div>')

def service_block():
    """Selected honors and service: the groups in service.yml, each item unless it is marked web: false
    (kept there for the CV); a group with nothing to show is left out, and the reviewer lists are not shown."""
    groups = ''
    for g in SERVICE['groups']:
        items = [i for i in g['items'] if i.get('web', True)]
        if not items:
            continue
        groups += (f'<div class="svc-group"><h3 class="minor">{e(g["title"])}</h3><ul class="svc">'
                   + ''.join(f'<li><span class="svc-what"><span class="svc-name">{e(i["name"])}</span><span class="svc-role">{e(i["role"])}</span></span>'
                             f'<span class="svc-year">{e(i.get("years", ""))}</span></li>' for i in items) + '</ul></div>')
    return f'<div class="svc-grid">{groups}</div>'

OCT = None
def oct_seg(image):
    """OCT B-scan with its annotated retinal layers drawn over it as bands, swept in one at a time; names below."""
    global OCT
    if OCT is None:
        import json
        OCT = json.load(open(os.path.join(ROOT, '_data', 'oct_layers.json')))
    w, h = OCT['w'], OCT['h']
    bands = ''.join(f'<path class="oct-l" style="--c:{L["color"]}" d="{L["d"]}"/>' for L in OCT['layers'])
    key = ''.join(f'<span style="--c:{L["color"]}">{e(L["name"])}</span>' for L in OCT['layers'])
    return (f'<svg class="oct-svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'   # a taller box trims the sides, never the layers
            f'<image data-href="assets/home/{e(image)}?v={ver("home/" + image)}" width="{w}" height="{h}"/>{bands}</svg>'   # fetched once the first slide is in
            f'<p class="oct-key">{key}</p>')

def camera_path():
    """The RVO-MIS camera path and the ground truth over SCARED sequence 1, top view (x-z), at equal scale."""
    import json
    d = json.load(open(os.path.join(ROOT, '_build', 'figures', 'sources', 'rvomis-seq1.json'), encoding='utf-8'))
    pts = {k: list(zip(d[k]['z'], d[k]['x'])) for k in ('gt', 'rvo')}
    al = pts['gt'] + pts['rvo']
    x0, x1 = min(p[0] for p in al), max(p[0] for p in al)
    y0, y1 = min(p[1] for p in al), max(p[1] for p in al)
    k = 200 / (x1 - x0)
    line = lambda c: ' '.join(f'{(x - x0) * k + 6:.1f},{(y1 - y) * k + 6:.1f}' for x, y in pts[c])
    return (f'<svg class="cam-path" viewBox="0 0 212 {(y1 - y0) * k + 12:.0f}" aria-hidden="true">'
            f'<polyline class="cp-gt" points="{line("gt")}"/><polyline class="cp-rvo" points="{line("rvo")}"/></svg>')

def dvt_clip(images):
    """Compression ultrasound as video: the stack of training clips from Fig. 2b of the lab's DVT video-classification
    study (each card one clip sampled uniformly from the same video), and beside it the clip embeddings a frozen
    VideoMAE encoder and a token mean give, one vector (column) per clip, drawn as a 5 x 7 block. A schematic:
    close from clip to clip, as embeddings of one examination are. Shown still; the OCT beside it carries the motion."""
    import random
    r = random.Random(7)
    base = [r.uniform(.2, .85) for _ in range(5)]                     # 5 values per vector, 7 clips: a 5 x 7 block
    cols = ''.join('<b>' + ''.join(f'<i style="--v:{max(.12, min(.95, v + r.uniform(-.2, .2))):.2f}"></i>' for v in base) + '</b>'
                   for _ in range(7))
    frames = ''.join(f'<img src="assets/home/{e(x)}?v={ver("home/" + x)}" alt="" decoding="async" loading="lazy">' for x in reversed(images))
    return (f'<div class="dvt-stack">{frames}</div><span class="dvt-arrow" aria-hidden="true"></span>'
            f'<div class="dvt-emb" aria-hidden="true"><div class="dvt-m">{cols}</div></div>')   # the caption names them

KD_CLASSES = [('statue', 6.0), ('angel', 3.6), ('bird', 2.6), ('person', 2.2), ('car', -1.0)]
def kd_bars():
    """Class bars for one image; JS sets their heights from the logits at the current temperature."""
    return ''.join(f'<span class="kd-b" data-z="{z}"><b class="kd-sb"></b><em>{e(c)}</em></span>' for c, z in KD_CLASSES)

def credit(c):
    """A photograph's credit line (who took it, when); any text before 'Photograph' is hidden on phones."""
    if not c: return ''
    k = c.find('Photograph')
    what, who = (c[:k], c[k:]) if k > 0 else ('', c)
    return f'<p class="slide-credit">' + (f'<span class="cr-what">{e(what)}</span>' if what else '') + f'{e(who)}</p>'

def page_home():
    """A full-width banner that turns through the three directions (image or muted video loop). Each slide's
    A quiet 'View research' link opens that direction; the row of named tabs along the bottom moves between them."""
    slides, tabs = '', ''
    ds = RESEARCH['directions']
    for n, d in enumerate(ds):
        bn = d.get('banner') or {}
        img, pos = bn.get('image', ''), bn.get('position', '50% 50%')
        src = f'assets/home/{e(img)}?v={ver("home/" + img)}' if img else ''
        if bn.get('gallery'):
            items, right = '', ''
            for g in bn['gallery']:
                imgs = g.get('images') or [g['image']]
                pics = ''.join(f'<img src="assets/home/{e(x)}?v={ver("home/" + x)}" alt="" decoding="async" loading="lazy">' for x in imgs)
                cls = ' gal-row' if len(imgs) > 1 else ''
                pics_style = f' style="grid-template-columns:repeat({len(imgs)},1fr)"' if len(imgs) > 1 else ''
                if g.get('kind') == 'oct':
                    pics, cls, pics_style = oct_seg(g['image']), ' gal-oct', ''
                if g.get('kind') == 'dvt':
                    pics, cls, pics_style = dvt_clip(imgs), ' gal-row gal-dvt', ''
                if g.get('kind') == 'path':
                    pics, cls, pics_style = pics + camera_path(), ' gal-oct gal-path', ''
                if g.get('kind') == 'graph': cls = ' gal-row gal-graph'
                if g.get('shape') == 'round': cls += ' gal-round'
                fig = (f'<figure class="gal-item{cls}"><div class="gal-pics"{pics_style}>{pics}</div>'
                       f'<figcaption><span>{e(g["label"])}</span>{e(g.get("task", ""))}</figcaption></figure>')
                if g.get('side') == 'right': right += fig
                else: items += fig
            media = f'<div class="gallery"><div class="gal-col">{items}</div><div class="gal-col gal-col-r">{right}</div></div>'
        elif bn.get('video'):
            media = (f'<video src="assets/home/{e(bn["video"])}?v={ver("home/" + bn["video"])}" poster="{src}" muted loop playsinline '
                     f'preload="{"auto" if n == 0 else "none"}" style="object-position:{e(pos)}"></video>')
        else:
            media = f'<img src="{src}" alt="" decoding="async"{" fetchpriority=\"high\"" if n == 0 else " loading=\"lazy\""} style="object-position:{e(pos)}">'
        num = ('I', 'II', 'III', 'IV', 'V', 'VI')[n]
        hidden = '' if n == 0 else ' aria-hidden="true"'
        # what the slide shows of the research, drawn over the photograph
        ov = ''
        sc = bn.get('script')
        if sc:
            frames = ''.join(f'<figure><img src="assets/home/{e(f)}?v={ver("home/" + f)}" alt="" loading="lazy"><figcaption>{e(t)}</figcaption></figure>'
                             for f, t in zip(sc.get('frames', []), sc.get('steps', [])))
            ov += (f'<div class="ov-script"><p class="ov-k">Query</p><p class="ov-q" data-t="{e(sc["query"])}">{e(sc["query"])}</p>'
                   + (f'<div class="ov-frames">{frames}</div>' if frames else '')
                   + (f'<p class="ov-credit">{e(sc["credit"])}</p>' if sc.get('credit') else '')
                   + f'<p class="ov-k">Response</p><p class="ov-a" data-t="{e(sc["answer"])}">{e(sc["answer"])}</p></div>')
        tk = bn.get('tokens')
        if tk:
            import json
            ov += (f'<div class="ov-script ov-eff">'
                   f'<div class="eff-sec eff-prune"><div class="tok-frame"><img src="assets/home/{e(tk["image"])}?v={ver("home/" + tk["image"])}" alt="" decoding="async" loading="lazy">'
                   f'<div class="tok-grid" aria-hidden="true">{"".join(f"<i data-s=\"{s}\" data-d=\"{d}\"></i>" for s, d in zip(tk["stage"], tk["delay"]))}</div></div>'
                   f'<div class="eff-txt"><p class="ov-k">Token pruning</p><div class="tok-stage" aria-hidden="true"><span>Layers 1–3</span><span>4–6</span><span>7–9</span><span>10–12</span></div>'
                   f'<p class="eff-m">Patches with the least attention are dropped as the image moves through the layers.</p></div></div>'
                   f'<div class="eff-sec eff-res"><p class="ov-k">{e(bn["result"]["name"])}</p>'
                   f'<p class="res-v"><span>{e(bn["result"]["value"][0])}</span><i aria-label="to">→</i><b>{e(bn["result"]["value"][1])}</b></p>'
                   f'<p class="eff-m">{e(bn["result"]["text"])}</p></div></div>')
        note = f'<p class="slide-note">{e(bn["note"])}</p>' if bn.get('note') else ''
        slides += (f'<div class="slide{" on" if n == 0 else ""}{" right" if bn.get("align") == "right" else ""}" role="group" aria-roledescription="slide" '
                   f'aria-label="{n + 1} of {len(ds)}"{hidden}>{media}{ov}'
                   f'<div class="slide-cap"><span class="slide-num">{num}</span><h2 class="slide-title">{e(d["title"])}</h2>{note}'
                   f'<a class="slide-more" href="{href("research", d["id"])}"{"" if n == 0 else " tabindex=\"-1\""}>View research</a></div>'
                   + credit(bn.get('credit')) + '</div>')
        short = d.get('short') or d['title']
        tabs += (f'<button type="button" class="btab{" on" if n == 0 else ""}" aria-pressed="{"true" if n == 0 else "false"}">'
                 f'<i aria-hidden="true"></i><span class="btab-n">{num}</span><span class="btab-t">{e(short)}</span><span class="btab-m">{e(d.get("tab") or short)}</span></button>')
    banner = (f'<section class="banner" aria-roledescription="carousel" aria-label="Research directions">'
              f'<div class="b-thesis"><h1>{e(SITE["statement"])}</h1>'          # the lab's thesis and its PI stay while slides turn
              f'<p class="b-pi"><a href="{href("people")}">{e(SITE["pi"]["name"])}</a><span>Principal Investigator</span></p></div>'
              f'<div class="slides">{slides}</div>'
              f'<button type="button" class="b-arrow b-prev" aria-label="Previous direction"></button>'
              f'<button type="button" class="b-arrow b-next" aria-label="Next direction"></button>'
              f'<div class="btabs" role="group" aria-label="Choose a direction">{tabs}</div></section>')
    return (banner
            + f'<section class="lux-hero"><span class="lux-rule" aria-hidden="true"></span>'
              f'<p class="lux-intro">{e(SITE["intro"].strip())}</p>'
              + (f'<p class="lux-partners"><span>In collaboration with</span>{"".join(f"<em>{e(x)}</em>" for x in SITE.get("partners", []))}</p>' if SITE.get('partners') else '')
              + '</section>'
            + f'<section class="lux-join"><p class="lux-num">Join the lab</p><p class="lux-join-t">{e(SITE["join"].strip())}</p>'
              f'<p><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></p></section>')

def page_research():
    out = [page_head('Research', 'Our research asks when a vision system has enough evidence to decide, and what it should do when it does not, in robotics and medicine.',
                     'Selected work, published and in progress.')]
    for n, d in enumerate(RESEARCH['directions']):
        topics = ''.join(f'<li>{e(t)}</li>' for t in d['topics'])
        numeral = ('I', 'II', 'III', 'IV', 'V', 'VI')[n]
        # each example carries its own paper and code links; no list of related papers under the section
        out.append(section(f'<span class="r-num" aria-hidden="true">{numeral}</span>{e(d["title"])}',
            f'<div class="r-text"><p class="lead">{e(d["summary"])}</p>{works(d) or plate(d) + (tiles(d) or f"<ul class=\"topics\">{topics}</ul>")}</div>',
            d['id'], 'stack numbered'))
    collab = ''.join(f'<div class="co-group"><h3 class="minor">{e(g["institution"])}</h3>'
                     + (('<ul class="co">' + ''.join(f'<li>{e(u)}</li>' for u in g['units']) + '</ul>') if g.get('units') else '')
                     + (f'<p class="co-note">{e(g["note"])}</p>' if g.get('note') else '')
                     + (f'<p class="co-note">{ext(BY_TITLE[g["paper"]]["url"], e(g["paper"]))}, <i>{venue_year(BY_TITLE[g["paper"]])}</i></p>' if g.get('paper') else '') + '</div>'   # a consortium: its paper, no units
                     for g in RESEARCH.get('collaborations', []))
    if collab:
        out.append(section('Collaborations', f'<div class="co-grid">{collab}</div>', 'collaborations'))
    return ''.join(out)

SHORT_PROGRAM = [('Electrical, Computing, and Software Engineering', 'ECSE'), (', Honors College', '')]

def program(s):
    """A member's program; on phones a shorter form, so the three-column grid does not repeat a long school name."""
    short = s
    for a, b in SHORT_PROGRAM:
        short = short.replace(a, b)
    if short == s:
        return e(s)
    return f'<span class="d-full">{e(s)}</span><abbr class="d-short" title="{e(s)}">{e(short)}</abbr>'


def page_publications():
    chips = ['<button type="button" class="chip" data-cat="" aria-pressed="true">All</button>']
    groups = []
    for key, label in PUB_SECTIONS:
        items = [p for p in PUBS if p.get('type') == key]
        if not items:
            continue
        items.sort(key=lambda p: -int(p['year']))
        chips.append(f'<button type="button" class="chip" data-cat="{key}" aria-pressed="false">{e(CHIP_LABEL.get(key, label))}</button>')
        groups.append(section(e(label), f'<ol class="pubs">{"".join(pub_item(p) for p in items)}</ol>', key, 'pub-group'))
    head = (f'<section class="page-head"><h1>Publications</h1><p>A complete list of publications is available on {ext(SITE["pi"]["scholar"], "Google Scholar")}.</p>'
            f'<div class="filters"><div class="chips" role="group" aria-label="Category">'
            # on phones the categories sit on two centred lines, four and the rest, instead of one row to scroll
            f'{"".join(chips[:4])}<span class="chips-br" aria-hidden="true"></span>{"".join(chips[4:])}</div></div></section>')
    return head + ''.join(groups) + '<p class="empty" id="pub-empty" hidden>No publications in this category.</p>'

def page_people():
    """Two tabs: Professor (PI and service) and Lab Members (current members and alumni).
    site.js shows one at a time from the URL hash; without script both show, one after the other."""
    prof = f'<section class="sec pi-sec" id="pi">{pi_block()}</section>' + section('Selected Honors and Professional Service', service_block(), 'service')
    mem = []
    for role, label in ROLES:
        ms = [m for m in PEOPLE['members'] if m.get('role') == role]
        if not ms:
            continue
        cards = ''.join(f'<li class="person">{photo(m.get("photo"), m["name"])}<p class="p-name">{e(m["name"])}</p>'
                        f'<p class="p-dept">{program(m.get("program", ""))}</p>'
                        + (f'<p class="p-dept">{e(m["note"])}</p>' if m.get('note') else '') + '</li>' for m in ms)
        mem.append(section(label, f'<ul class="people">{cards}</ul>', role))
    al = ''
    for g, label in ALUMNI_GROUPS:
        rows = [a for a in PEOPLE.get('alumni', []) if a.get('group') == g]
        if rows:
            al += (f'<div class="al-group"><h3 class="minor">{label}</h3><ul class="alumni">'
                   + ''.join(f'<li><span class="al-name">{e(a["name"])}</span><span>{e(a.get("years", ""))}</span>'
                             + (f'<span class="al-now">{e(a["now"])}</span>' if a.get('now') else '') + '</li>' for a in rows)
                   + '</ul></div>')
    mem.append(section('Alumni', f'<div class="al-grid">{al}</div>', 'alumni'))
    tabs = (f'<nav class="subtabs" aria-label="Team"><a href="#professor" data-tab="professor" aria-current="page">Principal Investigator</a>'
            f'<a href="#members" data-tab="members">Lab Members</a></nav>')
    return (f'<section class="page-head"><h1>Team</h1>{tabs}</section>'
            f'<div class="tabpanel" data-panel="professor">{prof}</div>'
            f'<div class="tabpanel" data-panel="members">{"".join(mem)}</div>')

def keep_codes(text):
    """Keep course codes such as (ECE 599) on one line."""
    import re
    return re.sub(r'\(([^)]*)\)', lambda m: '(' + m.group(1).replace(' ', '&nbsp;') + ')', text)


def page_teaching():
    courses = ''.join(f'<div class="item"><p class="item-code">{e(c["code"])}</p><h3 class="item-title">{e(c["title"])}</h3>'
                      f'<p class="item-meta">{e(c["detail"])}</p></div>' for c in TEACH['courses'])
    advising = ''.join(f'<li><span class="row-k">{e(a["year"])}</span><span>{keep_codes(e(a["text"]))}</span></li>' for a in TEACH['advising'])
    return (page_head('Teaching', 'Courses and research advising.')
            + section('Courses', courses, cls='quiet')
            + section('Vertically Integrated Projects', '<ul class="rows">' + ''.join(f'<li><span class="row-k">{e(v["since"])}</span><span>{e(v["text"])}</span></li>' for v in TEACH.get('vip', [])) + '</ul>', cls='quiet ruled')
            + section('Independent Study and Research Advising', f'<ul class="rows">{advising}</ul>', cls='quiet ruled'))

def page_resources():
    projects = [
        ('RVO-MIS', 'RVOMIS', 'Camera motion estimation from monocular surgical video.',
         'Recovers the camera path from an image sequence and its intrinsics; also usable as a baseline for monocular visual odometry.'),
        ('BCG-Former', 'BCGFormer', 'Hyperspectral image classification with band-contextual gating.',
         'Trains and evaluates on public hyperspectral benchmarks, including Pavia University, Houston, and WHU-Hi, and produces classification maps.'),
        ('FedTTA', 'federated-tta', 'Federated test-time adaptation under changing weather conditions.',
         'Trains FedAvg and FedBN baselines and adapts the global model to CIFAR-10-C fog without labels.'),
    ]
    github = SITE['github'].rstrip('/')
    software = ''.join(
        f'<div><p>{ext(github + "/" + repo, title)} — {keep(description)}</p>'
        f'<p class="item-code">{keep(detail)}</p></div>'
        for title, repo, description, detail in projects
    )
    return (page_head('Resources', 'Research software and lab documentation.')
            + section('Research Software', software
                      + f'<p>{ext(github, "All research repositories on GitHub")}</p>', sid='protocols', cls='quiet')
            + section('Lab Wiki', f'<p>Onboarding, compute, and lab practices for members are on the {ext(SITE["wiki"], "lab wiki")}.</p>', cls='quiet'))

PAGES = [('index', 'Home', page_home), ('research', 'Research', page_research), ('people', 'Team', page_people),
         ('publications', 'Publications', page_publications), ('teaching', 'Teaching', page_teaching), ('resources', 'Resources', page_resources)]

FONTS = ('<link rel="preload" href="assets/fonts/eb-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
         '<link rel="preload" href="assets/fonts/inter-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>')
# the home banner's panel sets its query and response in italic: fetched with the others there, so nothing reflows
FONTS_HOME = '<link rel="preload" href="assets/fonts/eb-garamond-latin-400-italic.woff2" as="font" type="font/woff2" crossorigin>'

def ver(name):
    """Short content hash appended to asset URLs so phones and browsers fetch a changed file instead of a cached copy."""
    import hashlib
    with open(os.path.join(ROOT, 'assets', name), 'rb') as f: return hashlib.sha1(f.read()).hexdigest()[:8]


def build_site(in_place=False):
    """Writes the pages. in_place=True writes them to the repository root next to assets/ (what GitHub
    Pages serves when it deploys from the main branch); otherwise to _site/ with a copy of assets/."""
    global MODE, OUT
    MODE = 'site'
    if in_place:
        OUT = ROOT
    else:
        if os.path.exists(OUT):
            shutil.rmtree(OUT)
        shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    desc = SITE.get('description') or SITE['intro'].strip().split('. ')[0] + '.'
    for key, name, fn in PAGES:
        title = f'{SITE["lab_name"]}, University of Arizona' if key == 'index' else f'{name} \u2014 {SITE["lab_name"]}'   # page, then site
        pdesc = (SITE.get('page_descriptions') or {}).get(key, desc)
        url = f'https://vsilab.github.io/{"" if key == "index" else key + ".html"}'
        doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#111111">
<title>{e(title)}</title><meta name="description" content="{e(pdesc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(pdesc)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{e(SITE["lab_name"])}"><meta property="og:url" content="{url}">
<meta property="og:image" content="https://vsilab.github.io/assets/og-image.png?v={ver('og-image.png')}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(SITE["lab_name"])}, University of Arizona"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://vsilab.github.io/assets/og-image.png?v={ver('og-image.png')}">
<link rel="icon" href="assets/favicon.png"><link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<script>document.documentElement.classList.add('js')</script>
{FONTS}{FONTS_HOME if key == 'index' else ''}<link rel="stylesheet" href="assets/style.css?v={ver('style.css')}"></head>
<body data-page="{key}"><a class="skip" href="#main">Skip to content</a>
{header(key)}
<main id="main" class="wrap">{fn()}</main>
{footer()}
<script src="assets/site.js?v={ver('site.js')}"></script></body></html>
'''
        with open(os.path.join(OUT, 'index.html' if key == 'index' else key + '.html'), 'w', encoding='utf-8') as f:
            f.write(sized(doc))
        if key == 'index':
            home_doc = doc
    # 404: served by GitHub Pages for any missing address, so every link and asset is written from the site root
    import re as _re
    nf = home_doc.split('<main id="main" class="wrap">')[0] + (
        '<main id="main" class="wrap"><section class="nf"><p class="nf-k">404</p><h1>This page does not exist.</h1>'
        f'<p>It may have moved. The <a href="{href("index")}">home page</a> and <a href="{href("research")}">research</a> are good places to start.</p></section></main>'
        + home_doc.split('</main>', 1)[1])
    nf = nf.replace(f'<title>{e(SITE["lab_name"])}, University of Arizona</title>', f'<title>Page not found \u2014 {e(SITE["lab_name"])}</title><meta name="robots" content="noindex">')
    nf = nf.replace(f'og:title" content="{e(SITE["lab_name"])}, University of Arizona"', f'og:title" content="Page not found \u2014 {e(SITE["lab_name"])}"')
    nf = nf.replace('data-page="index"', 'data-page="404"').replace(' aria-current="page"', '')
    nf = nf.replace('<link rel="canonical" href="https://vsilab.github.io/">', '')   # a missing page names no address of its own
    nf = _re.sub(r'(href|src)="(?!https?:|mailto:|#|/)', r'\1="/', nf)
    nf = nf.replace('url(assets/', 'url(/assets/')
    with open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8') as f:
        f.write(nf)
    # the page list for search engines, and where to find it (no dates, so these change only with the pages)
    locs = ''.join(f'\n  <url><loc>https://vsilab.github.io/{"" if key == "index" else key + ".html"}</loc></url>' for key, _, _ in PAGES)
    with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{locs}\n</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write('User-agent: *\nAllow: /\nSitemap: https://vsilab.github.io/sitemap.xml\n')

def _img_size(path):
    """Pixel size of a local JPEG or PNG, read from its header (no imaging library in CI)."""
    import struct
    try:
        with open(path, 'rb') as f: d = f.read(1 << 16)
    except OSError: return None
    m = re.search(rb'viewBox="0 0 ([\d.]+) ([\d.]+)"', d[:4000]) if path.endswith('.svg') else None
    if m: return round(float(m.group(1))), round(float(m.group(2)))
    if d[:4] == b'RIFF' and d[8:12] == b'WEBP':
        k = d[12:16]
        if k == b'VP8 ': w, h = struct.unpack('<HH', d[26:30]); return w & 0x3FFF, h & 0x3FFF
        if k == b'VP8L':
            b = int.from_bytes(d[21:25], 'little'); return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if k == b'VP8X': return int.from_bytes(d[24:27], 'little') + 1, int.from_bytes(d[27:30], 'little') + 1
    if d[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', d[16:24])
    if d[:2] == b'\xff\xd8':
        i = 2
        while i < len(d) - 9:
            if d[i] != 0xFF: i += 1; continue
            m = d[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack('>HH', d[i + 5:i + 9]); return w, h
            i += 2 + struct.unpack('>H', d[i + 2:i + 4])[0]
    return None

def sized(html):
    """Give every local <img> its width and height so the page does not move as images arrive."""
    def add(m):
        tag = m.group(0)
        if ' width=' in tag: return tag
        src = re.search(r'src="([^"?]+)', tag)
        wh = src and _img_size(os.path.join(ROOT, src.group(1)))
        return tag if not wh else tag.replace('<img ', f'<img width="{wh[0]}" height="{wh[1]}" ', 1)
    return re.sub(r'<img [^>]*>', add, html)

def build_preview(path):
    global MODE
    MODE = 'preview'
    views = ''.join(f'<div class="view" data-view="{k}" id="{"top" if k == "index" else k}"{"" if k == "index" else " hidden"}>{fn()}</div>'
                    for k, n, fn in PAGES)
    css = open(os.path.join(ROOT, 'assets', 'style.css'), encoding='utf-8').read()
    js = open(os.path.join(ROOT, 'assets', 'site.js'), encoding='utf-8').read()
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'''<title>VSI Lab Website</title>
<meta name="claude:viewport-fit-sides" content="cover">
<script>document.documentElement.classList.add('js')</script>{FONTS}<style>{css}</style>
<div data-preview="1"><a class="skip" href="#main">Skip to content</a>
{header('index')}
<main id="main" class="wrap">{views}</main>
{footer()}</div>
<script>window.VSI_PREVIEW=true;</script><script>{js}</script>
''')

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--in-place']
    build_site(in_place='--in-place' in sys.argv)
    if args:
        build_preview(args[0])
    print('Built', OUT)
