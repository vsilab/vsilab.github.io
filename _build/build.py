import re
#!/usr/bin/env python3
"""Builds the VSI Lab website from the YAML files in _data/ into _site/.

You normally never run this yourself: GitHub runs it on every commit
(.github/workflows/deploy.yml) and commits the updated pages. To preview on your own computer:

    pip install pyyaml
    python3 _build/build.py --in-place   # then open index.html
"""
import html, os, shutil, sys
import yaml

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(ROOT, '_site')
e = lambda s: html.escape(str(s), quote=True)

def load(name):
    with open(os.path.join(ROOT, '_data', name + '.yml'), encoding='utf-8') as f:
        return yaml.safe_load(f)

SITE, PEOPLE = load('site'), load('people')
PUBS = [p for p in load('publications') if p.get('status') != 'to-appear']   # accepted papers stay hidden until published
RESEARCH, SERVICE, TEACH = load('research'), load('service'), load('teaching')
BY_TITLE = {p['title'].strip(): p for p in PUBS}
OWNER = 'Eungjoo Lee'

NAV = [('index', 'Home'), ('research', 'Research'), ('people', 'Team'), ('publications', 'Publications'),
       ('teaching', 'Teaching'), ('resources', 'Resources')]
PUB_SECTIONS = [('chapter', 'Book Chapters'), ('journal', 'Journal Articles'), ('conference', 'Conference Papers'),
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

def page_head(title, text):
    return f'<section class="page-head"><h1>{title}</h1><p>{text}</p></section>'

def venue_year(p):
    return f'{e(p["venue"])}, {e(p["year"])}'

def pub_links(p):
    out = []
    if p.get('url'):
        out.append(ext(p['url'], 'Preprint' if 'arxiv.org' in p['url'] else 'Paper'))
    if p.get('code'):
        out.append(ext(p['code'], 'Code'))
    if p.get('project'):
        out.append(ext(p['project'], 'Project page'))
    return out

def short_authors(a):
    """Lists of five or more authors are shortened to the first author plus 'et al., including Eungjoo Lee'."""
    if ', including ' in a:                       # already shortened in the data, e.g. "A, B, et al., including ..."
        head = a.split(', including ')[0]
        return f'{head.split(",")[0].strip()} et al., including {OWNER}' if 'et al' in head else a
    names = [n.strip() for n in a.split(',')]
    if len(names) < 5 or OWNER not in names:
        return a
    return f'{OWNER} et al.' if names[0] == OWNER else f'{names[0]} et al., including {OWNER}'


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
        authors = (e(short).replace(OWNER, f'<b>{OWNER}</b>') + ' <span class="pub-note">(equal contribution)</span>'
                   + e(eq).replace(OWNER, f'<b>{OWNER}</b>'))
    else:
        authors = e(short).replace(OWNER, f'<b>{OWNER}</b>')
    note = f' <span class="pub-note">({e(note_txt)})</span>' if note_txt else ''
    links = pub_links(p)
    srch = e(' '.join(str(p.get(k, '')) for k in ('title', 'authors', 'venue', 'year')).lower())
    return (f'<li class="pub" data-search="{srch}"><span class="pub-year">{e(p["year"])}</span>'
            f'<div class="pub-body"><p class="pub-title">{title}</p><p class="pub-meta">{authors}{note}</p>'
            f'<p class="pub-meta"><i>{e(p["venue"])}</i></p>'
            + (f'<p class="pub-links">{"".join(links)}</p>' if links else '') + '</div></li>')

def figure(d):
    """Overview illustration for a research direction. A missing file shows a blank panel instead of a broken image."""
    f = d.get('figure') or ''
    if os.path.exists(os.path.join(ROOT, 'assets', 'figures', f)):
        img = (f'<img src="assets/figures/{e(f)}?v={ver("figures/" + f)}" alt="{e(d.get("figure_alt", d["title"]))}" loading="lazy" decoding="async" '
               f'onerror="vsiFigError(this)">')
        cls = ''
    else:
        img, cls = '', ' is-empty'
    return f'<figure class="fig{cls}"><div class="fig-mat">{img}<span class="fig-empty" aria-hidden="true"></span></div></figure>'


def photo(file, name, cls='portrait'):
    if file:
        return f'<div class="{cls}"><img src="assets/people/{e(file)}" alt="{e(name)}" loading="lazy" decoding="async"></div>'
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
            f'<a class="brand" href="{href("index")}"><span class="mark" role="img" aria-label="VSI"></span>'
            f'<span class="brand-name">{brand_lines()}</span>'
            f'<span class="seal-rule" aria-hidden="true"></span>'
            f'<span class="seal" role="img" aria-label="이응주" style="-webkit-mask-image:url(assets/seal.svg?v={ver("seal.svg")});mask-image:url(assets/seal.svg?v={ver("seal.svg")})"></span></a>'
            f'<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>'
            f'<nav id="nav" class="nav" aria-label="Main">{items}</nav></div></header>')

def footer():
    """Centered footer: lab name, affiliation, address, contact. Logo and profile links live in the header and PI section."""
    addr = ', '.join(f'<span class="nw">{e(x)}</span>' for x in SITE['address'])
    return (f'<footer class="foot"><div class="foot-in">'
            f'<p class="foot-name">{e(SITE["lab_name"])}</p>'
            f'<p><span class="nw">School of Electrical, Computing, and Software Engineering</span>, <span class="nw">University of Arizona</span></p>'
            f'<p>{addr}</p>'
            f'<p class="foot-contact"><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a><span>{e(SITE["phone"])}</span></p>'
            f'<p class="foot-copy">© 2026 {e(SITE["lab_name"])}, University of Arizona</p>'
            f'</div></footer>')

# ───────────────────────── pages ─────────────────────────
def pi_block():
    pi = SITE['pi']
    links = [ext(pi['scholar'], 'Google Scholar'), ext(pi['orcid'], 'ORCID'), f'<a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>']
    if pi.get('cv'):
        links.insert(0, ext(pi['cv'], 'Curriculum vitae'))
    return (f'<div class="pi"><div class="pi-text"><p class="pi-name">{e(pi["name"])}</p>'
            f'<p class="pi-roles">{"<br>".join(e(t) for t in pi["titles"])}</p>'
            + ''.join(f'<p>{e(b.strip())}</p>' for b in pi['bio'])
            + f'<p class="pi-links">{"".join(links)}</p></div>{photo(pi["photo"], pi["name"], "pi-photo portrait")}</div>')

def service_block():
    rv = SERVICE['reviewer']
    rvhtml = (f'<div class="svc-rv"><h3 class="minor">Reviewer</h3>'
               f'<p class="rv"><span>Journals</span>{", ".join(e(x) for x in rv["journals"])}</p>'
               f'<p class="rv"><span>Conferences</span>{", ".join(e(x) for x in rv["conferences"])}</p></div>')
    groups = ''.join(
        f'<div class="svc-group"><h3 class="minor">{e(g["title"])}</h3><ul class="svc">'
        + ''.join(f'<li><span class="svc-what"><span class="svc-name">{e(i["name"])}</span><span class="svc-role">{e(i["role"])}</span></span>'
                  f'<span class="svc-year">{e(i.get("years", ""))}</span></li>' for i in g['items']) + '</ul></div>'
        for g in SERVICE['groups'])
    return f'<div class="svc-grid">{groups}</div>{rvhtml}'

OCT = None
def oct_seg(image):
    """OCT B-scan with its retinal layers drawn over it as separate bands, one name per band below."""
    global OCT
    if OCT is None:
        import json
        OCT = json.load(open(os.path.join(ROOT, '_data', 'oct_layers.json')))
    w, h = OCT['w'], OCT['h']
    bands = ''.join(f'<path class="oct-l" style="--c:{L["color"]}" d="{L["d"]}"/>' for L in OCT['layers'])
    key = ''.join(f'<span style="--c:{L["color"]}">{e(L["name"])}</span>' for L in OCT['layers'])
    return (f'<svg class="oct-svg" viewBox="0 0 {w} {h}" aria-hidden="true">'
            f'<image href="assets/home/{e(image)}?v={ver("home/" + image)}" width="{w}" height="{h}"/>'
            f'<clipPath id="oct-sweep"><rect class="oct-sweep" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#oct-sweep)">{bands}</g></svg><p class="oct-key">{key}</p>')

def dvt_svg(texture):
    """Schematic of compression ultrasound: under probe pressure a healthy vein closes, a vein with clot does not."""
    tex = f'assets/home/{e(texture)}?v={ver("home/" + texture)}'
    def pane(x, clot, label):
        thr = ('<ellipse class="us-clot" cx="0" cy="0" rx="20" ry="13"/>' if clot else '')
        return (f'<g transform="translate({x},0)"><clipPath id="usc{x}"><rect width="170" height="128" rx="2"/></clipPath>'
                f'<g clip-path="url(#usc{x})"><image href="{tex}" x="-6" y="-4" width="182" height="140" preserveAspectRatio="none" class="us-tex"/>'
                f'<g class="us-art" transform="translate(58,70)"><circle r="12" class="us-lumen"/></g>'
                f'<g class="us-vein{" us-thr" if clot else ""}" transform="translate(108,72)"><ellipse rx="22" ry="15" class="us-lumen"/>{thr}</g></g>'
                f'<rect class="us-probe" x="20" y="-8" width="130" height="10" rx="2"/>'
                f'<text x="85" y="146" class="us-lab">{label}</text></g>')
    return (f'<svg class="dvt-svg" viewBox="0 0 360 152" aria-label="Schematic: a vein that closes under pressure, and one with clot that does not">'
            + pane(0, False, 'Compresses · no clot') + pane(190, True, 'Stays open · clot') + '</svg>')

def kd_bars():
    """Teacher's softened class probabilities (outlined) and the student's (filled), which JS moves toward the teacher's."""
    t = [0.46, 0.22, 0.14, 0.10, 0.08]
    return ''.join(f'<span class="kd-b"><i class="kd-tb" style="height:{v * 100 / 0.5:.0f}%"></i><b class="kd-sb" data-t="{v * 100 / 0.5:.0f}"></b></span>' for v in t)

def page_home():
    """A full-width banner that turns through the three directions (image or muted video loop). Each slide's
    Explore link opens that direction; the row of named tabs along the bottom moves between them."""
    slides, tabs = '', ''
    ds = RESEARCH['directions']
    for n, d in enumerate(ds):
        bn = d.get('banner') or {}
        img, pos = bn.get('image', ''), bn.get('position', '50% 50%')
        src = f'assets/home/{e(img)}?v={ver("home/" + img)}' if img else ''
        if bn.get('gallery'):
            items = ''
            for g in bn['gallery']:
                if g.get('kind') == 'oct':
                    pics, extra, cls = oct_seg(g['image']), '', ' gal-oct'
                elif g.get('kind') == 'dvt':
                    pics, extra, cls = dvt_svg(g['texture']), '', ' gal-dvt'
                else:
                    imgs = g.get('images') or [g['image']]
                    pics = ''.join(f'<img src="assets/home/{e(x)}?v={ver("home/" + x)}" alt="" decoding="async" loading="lazy">' for x in imgs)
                    cls = ' gal-row' if len(imgs) > 1 else ''
                items += (f'<figure class="gal-item{cls}"><div class="gal-pics">{pics}</div>'
                          f'<figcaption><span>{e(g["label"])}</span>{e(g.get("task", ""))}</figcaption></figure>')
            media = f'<div class="gallery">{items}</div>'
        elif bn.get('video'):
            media = (f'<video src="assets/home/{e(bn["video"])}?v={ver("home/" + bn["video"])}" poster="{src}" muted loop playsinline '
                     f'preload="{"auto" if n == 0 else "none"}" style="object-position:{e(pos)}"></video>')
        else:
            media = f'<img src="{src}" alt="" decoding="async"{"" if n == 0 else " loading=\"lazy\""} style="object-position:{e(pos)}">'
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
                   + f'<p class="ov-k">Response</p><p class="ov-a" data-t="{e(sc["answer"])}">{e(sc["answer"])}</p></div>')
        tk = bn.get('tokens')
        if tk:
            import json
            ov += (f'<div class="ov-script ov-eff">'
                   f'<div class="tok-frame"><img src="assets/home/{e(tk["image"])}?v={ver("home/" + tk["image"])}" alt="" decoding="async" loading="lazy">'
                   f'<canvas class="ov-tokens" data-poly="{e(json.dumps(tk["outline"]))}" aria-hidden="true"></canvas></div>'
                   f'<div class="eff-text"><p class="ov-k">Token pruning</p>'
                   f'<p class="tok-count"><span class="tok-n">192</span><span class="tok-of"> of 192 tokens</span></p>'
                   f'<p class="eff-m">Attention cost ∝ <i>N</i><sup>2</sup>: <span class="tok-cost">100%</span> of the full model</p></div>'
                   f'<div class="kd"><p class="ov-k">Knowledge distillation</p>'
                   f'<p class="kd-eq"><i>ℒ</i> = (1 − <i>α</i>)\u2009CE(<i>y</i>, <i>p</i><sub>s</sub>) + <i>α</i><i>T</i><sup>2</sup>\u2009KL(<i>p</i><sub>t</sub><sup>(<i>T</i>)</sup> ‖ <i>p</i><sub>s</sub><sup>(<i>T</i>)</sup>)</p>'
                   f'<div class="kd-bars" aria-hidden="true">{kd_bars()}</div>'
                   f'<p class="kd-key"><span class="kd-t">Teacher, softened by <i>T</i></span><span class="kd-s">Student</span></p></div></div>')
        note = f'<p class="slide-note">{e(bn["note"])}</p>' if bn.get('note') else ''
        slides += (f'<div class="slide{" on" if n == 0 else ""}{" right" if bn.get("align") == "right" else ""}" role="group" aria-roledescription="slide" '
                   f'aria-label="{n + 1} of {len(ds)}"{hidden}>{media}{ov}'
                   f'<div class="slide-cap"><span class="slide-num">{num}</span><h2 class="slide-title">{e(d["title"])}</h2>{note}'
                   f'<a class="slide-more" href="{href("research", d["id"])}"{"" if n == 0 else " tabindex=\"-1\""}>Explore</a></div></div>')
        short = d.get('short') or d['title']
        tabs += (f'<button type="button" class="btab{" on" if n == 0 else ""}" aria-pressed="{"true" if n == 0 else "false"}">'
                 f'<i aria-hidden="true"></i><span class="btab-n">{num}</span><span class="btab-t">{e(short)}</span></button>')
    banner = (f'<section class="banner" aria-roledescription="carousel" aria-label="Research directions">'
              f'<div class="slides">{slides}</div>'
              f'<button type="button" class="b-arrow b-prev" aria-label="Previous direction"></button>'
              f'<button type="button" class="b-arrow b-next" aria-label="Next direction"></button>'
              f'<div class="btabs" role="group" aria-label="Choose a direction">{tabs}</div></section>')
    return (banner
            + f'<section class="lux-hero"><h1>{e(SITE["statement"])}</h1><span class="lux-rule" aria-hidden="true"></span>'
              f'<p class="lux-intro">{e(SITE["intro"].strip())}</p></section>'
            + f'<section class="lux-join"><p class="lux-num">Join the lab</p><p class="lux-join-t">{e(SITE["join"].strip())}</p>'
              f'<p><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></p></section>')

def page_research():
    out = [page_head('Research', 'Our work follows three connected directions. Each is listed below with related papers.')]
    for n, d in enumerate(RESEARCH['directions']):
        topics = ''.join(f'<li>{e(t)}</li>' for t in d['topics'])
        papers = ''
        for t in d.get('papers', []):
            p = BY_TITLE.get(t.strip())
            if not p:
                print(f'warning: research.yml lists a paper not found in publications.yml: {t}', file=sys.stderr)
                continue
            ttl = ext(p['url'], e(p['title'])) if p.get('url') else e(p['title'])
            status = ', to appear' if p.get('status') == 'to-appear' else ''
            papers += f'<li>{ttl}<span>{venue_year(p)}{status}</span></li>'
        numeral = ('I', 'II', 'III', 'IV', 'V', 'VI')[n]
        out.append(section(f'<span class="r-num" aria-hidden="true">{numeral}</span>{e(d["title"])}',
            f'<div class="r-text"><p class="lead">{e(d["summary"])}</p>{figure(d)}<ul class="topics">{topics}</ul>'
            f'<h3 class="minor">Related papers</h3><ul class="r-papers">{papers}</ul></div>', d['id'], 'stack numbered'))
    collab = ''.join(f'<div class="co-group"><h3 class="minor">{e(g["institution"])}</h3><ul class="co">'
                     + ''.join(f'<li>{e(u)}</li>' for u in g.get('units', [])) + '</ul></div>'
                     for g in RESEARCH.get('collaborations', []))
    if collab:
        out.append(section('Collaborations', f'<div class="co-grid">{collab}</div>', 'collaborations'))
    return ''.join(out)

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
    head = (f'<section class="page-head"><h1>Publications</h1><p>Titles link to the published version or preprint where one is available. '
            f'A complete record is on {ext(SITE["pi"]["scholar"], "Google Scholar")}.</p>'
            f'<div class="filters"><div class="chips" role="group" aria-label="Category">{"".join(chips)}</div></div></section>')
    return head + ''.join(groups) + '<p class="empty" id="pub-empty" hidden>No publications in this category.</p>'

def page_people():
    """Two tabs: Professor (PI and service) and Lab Members (current members and alumni).
    site.js shows one at a time from the URL hash; without script both show, one after the other."""
    prof = section('Principal Investigator', pi_block(), 'pi') + section('Academic and Professional Service', service_block(), 'service')
    mem = []
    for role, label in ROLES:
        ms = [m for m in PEOPLE['members'] if m.get('role') == role]
        if not ms:
            continue
        cards = ''.join(f'<li class="person">{photo(m.get("photo"), m["name"])}<p class="p-name">{e(m["name"])}</p>'
                        f'<p class="p-dept">{e(m.get("program", ""))}</p>'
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
    tabs = (f'<nav class="subtabs" aria-label="Team"><a href="#professor" data-tab="professor" aria-current="page">Professor</a>'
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
            + section('Independent Study and Research Advising', f'<ul class="rows">{advising}</ul>', cls='quiet ruled'))

def page_resources():
    return (page_head('Resources', 'Datasets, benchmarks, and software from the lab.')
            + section('Datasets and Benchmarks', '<p>We are preparing datasets and benchmarks in surgical video, visual question answering, '
                      'ultrasound imaging, and multiview and egocentric perception. Release details will be posted here.</p>', cls='quiet')
            + section('Code', f'<p>Public repositories that accompany our papers are on {ext(SITE["github"], "GitHub")}.</p>', cls='quiet')
            + section('Lab Wiki', f'<p>Onboarding, compute, and lab practices for members are on the {ext(SITE["wiki"], "lab wiki")}.</p>', cls='quiet'))

PAGES = [('index', 'Home', page_home), ('research', 'Research', page_research), ('people', 'Team', page_people),
         ('publications', 'Publications', page_publications), ('teaching', 'Teaching', page_teaching), ('resources', 'Resources', page_resources)]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@400;500&display=swap">')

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
    desc = SITE['intro'].strip().split('. ')[0] + '.'
    for key, name, fn in PAGES:
        title = f'{SITE["lab_name"]}, University of Arizona' if key == 'index' else f'{name}, {SITE["lab_name"]}'
        doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{e(SITE["lab_name"])}"><meta property="og:url" content="https://vsilab.github.io/{"" if key == "index" else key + ".html"}">
<meta property="og:image" content="https://vsilab.github.io/assets/og-image.png?v={ver('og-image.png')}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(SITE["lab_name"])}, University of Arizona"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://vsilab.github.io/assets/og-image.png?v={ver('og-image.png')}">
<link rel="icon" href="assets/favicon.png"><link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{FONTS}<link rel="stylesheet" href="assets/style.css?v={ver('style.css')}"></head>
<body data-page="{key}"><a class="skip" href="#main">Skip to content</a>
{header(key)}
<main id="main" class="wrap">{fn()}</main>
{footer()}
<script src="assets/site.js?v={ver('site.js')}"></script></body></html>
'''
        with open(os.path.join(OUT, 'index.html' if key == 'index' else key + '.html'), 'w', encoding='utf-8') as f:
            f.write(sized(doc))

def _img_size(path):
    """Pixel size of a local JPEG or PNG, read from its header (no imaging library in CI)."""
    import struct
    try:
        with open(path, 'rb') as f: d = f.read(1 << 16)
    except OSError: return None
    m = re.search(rb'viewBox="0 0 ([\d.]+) ([\d.]+)"', d[:4000]) if path.endswith('.svg') else None
    if m: return round(float(m.group(1))), round(float(m.group(2)))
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
{FONTS}<style>{css}</style>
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
