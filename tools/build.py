#!/usr/bin/env python3
"""Build the static pages of ravirasputin.github.io.

Sources live in src/ (page bodies in src/pages/, shared nav, footer and structured
data beside them). Run `python3 tools/build.py` from the repository root; it writes
index.html and one index.html per sub-folder (about/, publications/, ...) plus sitemap.xml.
"""
import json, re, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://ravirasputin.github.io'
CSS_V = '20261224b'
UPDATED = '6 December 2026'
UPDATED_ISO = '2026-12-06'

PAGES = [  # slug, path, nav href, description
 ('home', '/', None, 'Ravi Kumar, Senior Research Fellow and PhD candidate in International Relations, Central University of Kerala. Research on status, rising powers, and India’s foreign and nuclear policy.'),
 ('about', '/about/', '/about/', 'Biography of Ravi Kumar: education, research interests and academic background.'),
 ('research', '/research/', '/research/', 'Research profile: status and recognition, region formation and rising powers, India’s foreign and nuclear policy, and the Indo-Pacific.'),
 ('publications', '/publications/', '/publications/', 'Journal articles, book chapters and books by Ravi Kumar.'),
 ('research-in-progress', '/research-in-progress/', '/research-in-progress/', 'Current projects, forthcoming publications and manuscripts under review.'),
 ('phd-record', '/phd-record/', '/phd-record/', 'Dated record of the PhD programme at the Central University of Kerala, with courses, certificates, talks and seminars.'),
 ('pmml-archive', '/pmml-archive/', '/pmml-archive/', 'Scans of Nehru-era J.N. (S.G.) files from the Prime Ministers\' Museum and Library, arranged by year, with downloadable PDFs.'),
 ('datasets', '/datasets/', '/datasets/', 'Open datasets: Lok Sabha and Rajya Sabha debates (Harvard Dataverse) and the Foreign Affairs Record archive.'),
 ('book-reviews', '/book-reviews/', '/book-reviews/', 'Published book reviews by Ravi Kumar, with covers, summaries and DOIs.'),
 ('talks', '/talks/', '/talks/', 'Talks, invited lectures and conference papers.'),
 ('teaching', '/teaching/', '/teaching/', 'Courses taught, courses prepared to teach, and the UGC NET Paper 1 preparation programme.'),
 ('cv', '/cv/', '/cv/', 'Curriculum vitae of Ravi Kumar: education, research positions, awards, academic service and skills.'),
 ('book', '/book/', '/book/', 'UGC NET Paper 1: Teaching and Research Aptitude, Unit-wise Question Bank, and its free companion booklet.'),
 ('reading', '/reading/', '/reading/', 'Books currently being read and books finished, with short notes.'),
 ('photographs', '/photographs/', None, 'Photographs from talks and teaching.'),
 ('writing', '/writing/', '/writing/', 'Essays, stories and occasional notes by Ravi Kumar.'),
 ('contact', '/contact/', '/contact/', 'Contact details, academic profiles and CV download.'),
]
COFFEE_URL = 'https://buymeacoffee.com/ravikalonia'  # set to the Buy Me a Coffee page, e.g. 'https://buymeacoffee.com/yourname'; empty hides every coffee link
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
def nice_date(d):
    y, m, dd = d.split('-'); return '%d %s %s' % (int(dd), MONTHS[int(m) - 1], y)
def inline(t):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)', lambda m: '<a class="text-link" href="%s">%s</a>' % (m.group(2), m.group(1)), t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'<em>\1</em>', t)
    t = t.replace('&quot;', '"')
    return t
def md(text):
    out, para, items = [], [], []
    def flush():
        nonlocal para, items
        if para: out.append('<p>%s</p>' % inline(' '.join(para))); para = []
        if items: out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(i) for i in items)); items = []
    for line in text.split('\n'):
        l = line.rstrip()
        if not l.strip(): flush()
        elif l.startswith('## '): flush(); out.append('<h2>%s</h2>' % inline(l[3:]))
        elif l.startswith('### '): flush(); out.append('<h3>%s</h3>' % inline(l[4:]))
        elif l.startswith('> '): flush(); out.append('<blockquote><p>%s</p></blockquote>' % inline(l[2:]))
        elif l.startswith('- '):
            if para: flush()
            items.append(l[2:])
        else:
            if items: flush()
            para.append(l.strip())
    flush(); return '\n'.join(out)
def load_posts():
    posts = []; d = os.path.join(ROOT, 'src/posts')
    for f in sorted(os.listdir(d)):
        if f.startswith('_') or not f.endswith('.md'): continue
        head, _, body = open(os.path.join(d, f), encoding='utf-8').read().partition('\n---\n')
        meta = dict(l.split(':', 1) for l in head.strip().split('\n') if ':' in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        meta['slug'] = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', f[:-3]); meta['body'] = md(body)
        posts.append(meta)
    return sorted(posts, key=lambda p: p['date'], reverse=True)
POSTS = load_posts()
def coffee_box():
    if not COFFEE_URL: return ''
    return ('<div class="coffee-box"><div><p>If something here helped you, you can <a class="text-link" href="%s" target="_blank" rel="noopener noreferrer">buy me a coffee<span class="sr-only"> (opens in a new tab)</span></a>.</p>'
            '<p class="coffee-upi">In India you can also pay by UPI: scan the code with any UPI app.</p></div>'
            '<img class="upi-qr" src="/assets/images/upi-qr.png" alt="UPI QR code for supporting Ravi Kumar" width="150" height="141" loading="lazy"></div>') % COFFEE_URL
def read(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;')

layout = read('src/layout.html')
nav_t = read('src/nav.html'); foot_t = read('src/footer.html').replace('25 November 2026', UPDATED).replace('2026-11-25', UPDATED_ISO).replace('{{COFFEELINK}}', ('<a href="%s" target="_blank" rel="noopener noreferrer">Buy me a coffee<span class="sr-only"> (opens in a new tab)</span></a>' % COFFEE_URL) if COFFEE_URL else '')
lb = read('src/lightbox.html')
ld = json.load(open(os.path.join(ROOT, 'src/jsonld.json'), encoding='utf-8'))
graph = ld['@graph']
def ld_for(slug):
    if slug == 'home': keep = [g for g in graph if g['@type'] == 'Person']
    elif slug == 'book': keep = [g for g in graph if g['@type'] == 'Book']
    elif slug == 'datasets': keep = [g for g in graph if g['@type'] == 'Dataset']
    else: return ''
    return '<script type="application/ld+json">\n' + json.dumps({'@context': ld['@context'], '@graph': keep}, ensure_ascii=False) + '\n  </script>'

HIDDEN = {'thesis'}  # built but kept out of the sitemap and marked noindex
urls = []
for slug, path, navhref, desc in PAGES:
    body = read('src/pages/%s.html' % slug)
    if slug == 'writing':
        lst = ''.join('<li class="post-item"><h3><a href="/writing/%s/">%s</a></h3><p class="post-meta">%s</p><p>%s</p></li>' % (p['slug'], inline(p['title']), nice_date(p['date']), inline(p.get('summary', ''))) for p in POSTS) if POSTS else '<p class="section-desc">The first posts are on their way.</p>'
        body = body.replace('{{POSTS}}', '<ul class="post-list">%s</ul>' % lst if POSTS else lst)
    body = body.replace('{{COFFEE}}', coffee_box())
    h2 = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
    base = 'Ravi Kumar | International Relations, Central University of Kerala'
    title = base if slug == 'home' else re.sub(r'<[^>]+>', '', h2.group(1)).strip() + ' | Ravi Kumar'
    nav = nav_t
    if navhref:
        nav = nav.replace('<a href="%s">' % navhref, '<a href="%s" class="active-link" aria-current="page">' % navhref)
        if navhref in ('/research/', '/publications/', '/research-in-progress/', '/pmml-archive/'):
            nav = nav.replace('class="nav-group-toggle" aria-expanded="false" aria-controls="navResearch"', 'class="nav-group-toggle active-link" aria-expanded="false" aria-controls="navResearch"')
        if navhref in ('/talks/', '/datasets/', '/phd-record/', '/book-reviews/', '/book/', '/reading/'):
            nav = nav.replace('class="nav-group-toggle" aria-expanded="false" aria-controls="navMore"', 'class="nav-group-toggle active-link" aria-expanded="false" aria-controls="navMore"')
    has_lb = 'gallery-open' in body
    redirect = ''
    if slug == 'home':
        m = {'about': '/about/', 'research': '/research/', 'publications': '/publications/', 'in-progress': '/research-in-progress/', 'datasets': '/datasets/',
             'book-reviews': '/book-reviews/', 'conferences': '/talks/', 'teaching': '/teaching/', 'cv': '/cv/', 'book': '/book/', 'current-reads': '/reading/',
             'gallery': '/photographs/', 'contact': '/contact/', 'net-programme': '/teaching/#net-programme', 'companion': '/book/#companion',
             'education': '/cv/#education', 'experience': '/cv/#experience', 'awards': '/cv/#awards', 'service': '/cv/#service', 'skills': '/cv/#skills'}
        redirect = '<script>(function(){var m=%s,h=location.hash.slice(1);if(h&&m[h])location.replace(m[h]);})();</script>' % json.dumps(m)
    html = (layout.replace('{{TITLE}}', esc(title)).replace('{{DESC}}', esc(desc)).replace('{{CANON}}', SITE + path)
            .replace('{{OGIMG}}', SITE + '/assets/images/og-image.jpg').replace('{{JSONLD}}', ld_for(slug)).replace('{{REDIRECT}}', redirect)
            .replace('{{ROBOTS}}', '<meta name="robots" content="noindex, nofollow">' if slug in HIDDEN else '').replace('{{CSSV}}', CSS_V).replace('{{BODYCLASS}}', '' if slug == 'home' else ' class="is-subpage"')
            .replace('{{NAV}}', nav).replace('{{MAIN}}', body).replace('{{LIGHTBOX}}', lb if has_lb else '').replace('{{FOOTER}}', foot_t))
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    if slug not in HIDDEN: urls.append(SITE + path)

for p in POSTS:
    path = '/writing/%s/' % p['slug']
    body = '<section id="post"><div class="container"><article class="post"><p class="post-back"><a class="text-link" href="/writing/">Writing</a></p><h1 class="section-title">%s</h1><p class="post-meta">%s</p><div class="post-body">%s</div>%s</article></div></section>' % (inline(p['title']), nice_date(p['date']), p['body'], coffee_box())
    nav = nav_t.replace('<a href="/writing/">', '<a href="/writing/" class="active-link" aria-current="page">')
    html = (layout.replace('{{TITLE}}', esc(re.sub('<[^>]+>', '', inline(p['title'])) + ' | Ravi Kumar')).replace('{{DESC}}', esc(p.get('summary', ''))).replace('{{CANON}}', SITE + path)
            .replace('{{OGIMG}}', SITE + '/assets/images/og-image.jpg').replace('{{JSONLD}}', '').replace('{{REDIRECT}}', '').replace('{{ROBOTS}}', '').replace('{{CSSV}}', CSS_V)
            .replace('{{BODYCLASS}}', ' class="is-subpage"').replace('{{NAV}}', nav).replace('{{MAIN}}', body).replace('{{LIGHTBOX}}', '').replace('{{FOOTER}}', foot_t))
    out = os.path.join(ROOT, path.strip('/'), 'index.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html); urls.append(SITE + path)

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls: sm.append('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, UPDATED_ISO))
sm.append('</urlset>')
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
print('built', len(PAGES), 'pages')
