#!/usr/bin/env python3
"""Build the non-cash giving pages from content/*.md.

Each content/<a>__<b>.md becomes /<a>/<b>/index.html plus a clean Markdown copy at /<a>/<b>/index.md,
so the HTML page and its Markdown version always carry the same text.
Run from the repo root:  python3 tools/build_give.py
Requires: pip install markdown
"""
import re, os, json, glob, html, sys
import markdown

SITE = 'https://marylandfurbabies.org'
ORG = {"@type": "NGO", "@id": SITE + "/#org", "name": "Maryland Fur Babies", "alternateName": "Maryland Fur Babies Inc",
       "url": SITE + "/", "logo": SITE + "/assets/maryland-fur-babies-logo.webp", "email": "marylandfurbabies@gmail.com",
       "taxID": "83-4101673", "nonprofitStatus": "Nonprofit501c3", "foundingDate": "2019",
       "address": {"@type": "PostalAddress", "addressLocality": "Baltimore", "addressRegion": "MD", "addressCountry": "US"},
       "areaServed": {"@type": "Country", "name": "United States"},
       "knowsAbout": ["animal rescue", "real estate donation", "land donation", "charitable gifts of real property"],
       "sameAs": ["https://www.tiktok.com/@marylandfurbabies", "https://www.facebook.com/profile.php?id=61576079746308",
                  "https://app.candid.org/profile/9790874/maryland-fur-babies-83-4101673", "https://www.charitynavigator.org/ein/834101673"]}

GTAG = """<!-- Google tag (gtag.js) - Google Ads AW-17659713729 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-17659713729"></script>
<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','AW-17659713729');gtag('config','G-85K1KG6R5Z');
</script>"""

HEADER = """<div class="stripe"></div>
<header><div class="wrap head"><a href="/"><img class="logo" alt="Maryland Fur Babies home" src="assets/maryland-fur-babies-logo.webp" width="720" height="562"></a><nav class="nav" aria-label="Main"><a href="animals.html">The animals</a><a href="about.html">About</a><a href="help.html">How to Help</a><a href="donate-real-estate/" aria-current=page>Donate property</a><a href="blog/">Blog</a><a href="contact.html">Contact</a><a class="donate-top" href="donate.html">Donate</a></nav></div></header>"""

FOOTER = """<footer><div class="wrap"><div class="foot"><div><h3>Maryland Fur Babies</h3><p>A small, family run, grass roots 501(c)(3) animal rescue based in Maryland with nationwide reach. We feed, treat and protect stray, abandoned and neglected animals.</p><p>Baltimore, Maryland · <a href="mailto:marylandfurbabies@gmail.com">marylandfurbabies@gmail.com</a></p></div><div><h3 style="font-size:20px">Explore</h3><div class="foot-links"><a href="/">Home</a><a href="animals.html">The animals</a><a href="about.html">About us</a><a href="help.html">How to help</a><a href="resources.html">Pet resources</a><a href="contact.html">Contact</a><a href="press.html">Press kit</a></div></div><div><h3 style="font-size:20px">Support</h3><div class="foot-links"><a href="donate.html">Donate</a><a href="donate-real-estate/">Donate real estate</a><a href="blog/">Property giving blog</a><a href="donate-land/">Donate land</a><a href="donate-house-to-charity/">Donate a house</a><a href="donate-land-to-charity/">Who accepts donated land</a><a href="real-estate-donation-tax-deduction/">Tax deduction and estimator</a><a href="donate-inherited-house/">Donate an inherited house</a><a href="donate-rental-property/">Donate a rental property</a><a href="donate-real-estate/#real-estate-donation-rules-by-state">Property gifts by state</a><a href="donate-real-estate/options/">Compare ways to give property</a><a href="https://app.candid.org/profile/9790874/maryland-fur-babies-83-4101673" target="_blank" rel="noopener">Candid Platinum 2026 · Verify our 501(c)(3)</a><span>EIN 83-4101673</span></div></div></div><div class="small">© 2026 Maryland Fur Babies Inc. All rights reserved. IRS-recognized 501(c)(3) public charity, EIN 83-4101673. Contributions are tax-deductible as allowed by law. Nothing on this site is tax or legal advice.</div></div></footer>"""

def form(src):
    return f"""<form id="start" class="give-form" action="https://formsubmit.co/a6b559856c876a500b2043c726342337" method="POST">
<h2>Tell us about the property</h2>
<p class="give-sub">No commitment. A real person reads every message and replies by email, usually within 2 business days.</p>
<input type="hidden" name="_subject" value="Property donation inquiry ({src})">
<input type="hidden" name="_next" value="{SITE}/donate-real-estate/thank-you.html">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="true">
<input type="hidden" name="_blacklist" value="crypto,bitcoin,backlinks,backlink,SEO services,search engine optimization,rank your website,first page of google,web design,website design,lifetime access,one-time payment,money back guarantee,founders discount,discount,promo code,limited time offer,unsubscribe,casino,viagra,loan offer,guest post,AI twin,voice cloning,lead generation service,appointment setting,virtual assistant,click here,tumy.cc,bit.ly">
<input type="hidden" name="source_page" value="give-{src}">
<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="give-row"><label>Your name<input name="name" required autocomplete="name"></label><label>Email<input type="email" name="email" required autocomplete="email"></label></div>
<div class="give-row"><label>Phone <span>(optional)</span><input type="tel" name="phone" autocomplete="tel"></label><label>State the property is in<input name="property_state" required placeholder="e.g. Maryland"></label></div>
<div class="give-row"><label>Type of property<select name="property_type"><option>House or condo</option><option>Vacant land</option><option>Rental property</option><option>Commercial property</option><option>A share of a property</option><option>Something else</option></select></label><label>Address or parcel number <span>(optional)</span><input name="property_address"></label></div>
<div class="give-row"><label>Roughly what is it worth?<select name="est_value"><option>Not sure</option><option>Under $25,000</option><option>$25,000 to $100,000</option><option>$100,000 to $300,000</option><option>Over $300,000</option></select></label><label>Is anything owed on it? <span>(mortgage, taxes, liens)</span><select name="owed"><option>Nothing owed</option><option>A little, compared to its value</option><option>A lot, compared to its value</option><option>Not sure</option></select></label></div>
<label>Anything we should know <span>(owners, taxes owed, liens, who lives there)</span><textarea name="situation" rows="4" required></textarea></label>
<button class="btn primary" type="submit">Send my property details</button>
<p class="give-status" role="status" aria-live="polite"></p>
<p class="note">Prefer email? Write to <a href="mailto:marylandfurbabies@gmail.com?subject=Property%20donation">marylandfurbabies@gmail.com</a>. This form is delivered to our inbox by FormSubmit. We use what you send only to answer you and never sell or share it.</p>
</form>"""

MD_FORM = "**Start a donation:** use the short form at {url}#start or email marylandfurbabies@gmail.com with the property's state, type and a few lines about the situation. No commitment.\n"

EST = '''<form id="est" class="give-form" novalidate>
<div class="give-row"><label>Property value today<input id="est-value" inputmode="numeric" placeholder="e.g. 250000"></label><label>What you paid, plus improvements<input id="est-basis" inputmode="numeric" placeholder="e.g. 90000"></label></div>
<div class="give-row"><label>Your adjusted gross income<input id="est-agi" inputmode="numeric" placeholder="e.g. 150000"></label><label>Your federal tax bracket<select id="est-rate"><option value="0.10">10%</option><option value="0.12">12%</option><option value="0.22">22%</option><option value="0.24" selected>24%</option><option value="0.32">32%</option><option value="0.35">35%</option><option value="0.37">37%</option></select></label></div>
<label>Your long-term capital gains rate<select id="est-cg"><option value="0">0%</option><option value="0.15" selected>15%</option><option value="0.20">20%</option></select></label>
<div id="est-out" class="answer" role="status" aria-live="polite"></div>
</form><script src="assets/estimator.js?v=1" defer></script>'''

def parse(path):
    raw = open(path, encoding='utf-8').read()
    _, fm, body = raw.split('---\n', 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, v = line.split(': ', 1)
        meta[k.strip()] = v.strip()
    return meta, body.strip()

def faq_pairs(body):
    m = re.search(r'^## Common questions\n(.*)\Z', body, re.S | re.M)
    if not m: return []
    out = []
    for q, a in re.findall(r'^### (.+?)\n\n(.+?)(?=\n\n### |\Z)', m.group(1), re.S | re.M):
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a.strip())
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        out.append((q.strip(), re.sub(r'\s+', ' ', text)))
    return out

def build(path):
    meta, body = parse(path)
    slug = os.path.basename(path)[:-3].replace('__', '/')
    url = f'{SITE}/{slug}/'
    title, desc = meta['title'], meta['description']
    assert len(title) <= 60, (slug, 'title', len(title))
    assert 120 <= len(desc) <= 160, (slug, 'description', len(desc))
    assert body.count('## The short answer') == 1, slug
    md = markdown.Markdown(extensions=['tables', 'sane_lists', 'toc'])
    body_html = md.convert(body.replace('[[FORM]]', '\n\nFORMTOKEN\n\n'))
    body_html = body_html.replace('<p>FORMTOKEN</p>', form(meta['source_page'])).replace('<p>[[ESTIMATOR]]</p>', EST)
    body_html = body_html.replace('<table>', '<div class="tablewrap"><table>').replace('</table>', '</table></div>')
    body_html = body_html.replace('<h2 id="the-short-answer">The short answer</h2>\n<p>', '<h2 id="the-short-answer">The short answer</h2>\n<p class="answer">')
    assert 'class="answer"' in body_html, slug
    has_form = '[[FORM]]' in body
    crumbs = [('Home', '/')]
    if meta.get('parent'):
        n, h = meta['parent'].split('|'); crumbs.append((n, h))
    if meta.get('parent2'):
        n, h = meta['parent2'].split('|'); crumbs.append((n, h))
    crumbs.append((meta['crumb'], None))
    crumb_html = ' / '.join(f'<a href="{h}">{n}</a>' if h else n for n, h in crumbs)
    faqs = faq_pairs(body)
    graph = [ORG,
             {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
              "dateModified": meta['updated'], "inLanguage": "en-US", "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "Maryland Fur Babies"},
              "about": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "name": n, "item": (SITE + h) if h else url} for i, (n, h) in enumerate(crumbs)]}]
    if slug.startswith('blog/'):
        graph.append({"@type": "BlogPosting", "@id": url + "#post", "headline": meta['h1'], "description": desc, "url": url,
                      "datePublished": meta.get('published', meta['updated']), "dateModified": meta['updated'], "inLanguage": "en-US",
                      "mainEntityOfPage": {"@id": url + "#page"}, "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"},
                      "image": SITE + "/assets/photos/colony.jpg"})
    if faqs:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    e = html.escape
    cta = '<p style="margin-top:22px"><a class="btn primary" href="#start">Start a property donation</a></p>' if has_form else '<p style="margin-top:22px"><a class="btn primary" href="/donate-real-estate/#start">Start a property donation</a></p>'
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{GTAG}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" type="text/markdown" href="{url}index.md" title="Markdown version of this page">
<meta name="theme-color" content="#a51c30">
<link rel="icon" href="assets/maryland-fur-babies-logo.jpg">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Maryland Fur Babies">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/photos/colony.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<base href="/">
<link rel="stylesheet" href="assets/site.css?v=2">
</head>
<body>
{HEADER}
<main>
<section class="page-hero"><div class="wrap"><div class="crumbs">{crumb_html}</div><div class="eyebrow">{e(meta['eyebrow'])}</div><h1 class="give-h1">{e(meta['h1'])}</h1><p class="section-intro">{e(meta['intro'])}</p>{cta}<p class="privacy" style="margin-top:14px"><strong>501(c)(3) nonprofit · EIN 83-4101673</strong> · Candid Platinum Seal of Transparency 2026 · Last reviewed {meta['updated']}</p></div></section>
<section class="white"><div class="wrap prose give">
{body_html}
<p class="note" style="margin-top:34px">Maryland Fur Babies is a charity, not a tax or legal adviser. This page is general information. Please confirm your own situation with a qualified professional.</p>
</div></section>
</main>
{FOOTER}
<script src="assets/give.js?v=1" defer></script>
</body>
</html>
"""
    out_dir = slug
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page)
    md_body = body.replace('[[FORM]]', MD_FORM.format(url=url)).replace('[[ESTIMATOR]]', f'An interactive estimator is on the web page: {url}')
    md_body = re.sub(r'\]\((/[^)]*)\)', lambda m: f']({SITE}{m.group(1)})', md_body)
    mirror = (f"# {meta['h1']}\n\n> {meta['intro']}\n\n"
              f"- Organization: Maryland Fur Babies Inc, 501(c)(3) public charity, EIN 83-4101673\n"
              f"- Web page: {url}\n- Last reviewed: {meta['updated']}\n\n{md_body}\n\n---\n"
              f"Maryland Fur Babies is a charity, not a tax or legal adviser. General information only.\n")
    open(os.path.join(out_dir, 'index.md'), 'w', encoding='utf-8').write(mirror)
    return {'slug': slug, 'url': url, 'title': title, 'desc': desc, 'updated': meta['updated'], 'published': meta.get('published', ''), 'h1': meta['h1'], 'tag': meta.get('tag', ''), 'faqs': len(faqs),
            'words': len(re.sub(r'[#*|\[\]()]', ' ', body).split())}

if __name__ == '__main__':
    pages = [build(p) for p in sorted(glob.glob('content/*.md'))]
    json.dump(pages, open('tools/give-pages.json', 'w'), indent=1)
    for p in pages: print(f"{p['words']:5d} words  {p['faqs']} FAQs  {len(p['title'])}/{len(p['desc'])}  {p['url']}")
