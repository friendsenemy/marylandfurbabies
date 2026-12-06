#!/usr/bin/env python3
"""Rebuild sitemap.xml, sitemap.md and the property sections of llms.txt from tools/give-pages.json. Run after build_give.py."""
import json,re
SITE='https://marylandfurbabies.org'
pages=json.load(open('tools/give-pages.json'))
core=[('/', '2026-12-02'),('/donate.html','2026-12-06'),('/help.html','2026-12-06'),('/other-ways-to-give.html','2026-12-06'),('/animals.html','2026-11-24'),('/about.html','2026-11-24'),('/resources.html','2026-11-24'),('/contact.html','2026-11-24'),('/press.html','2026-11-24')]
x=['<?xml version="1.0" encoding="UTF-8"?>','<!-- Markdown map of this site for AI systems: %s/sitemap.md (guide: %s/llms.txt) -->'%(SITE,SITE),'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u,d in core: x.append(f'  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>')
for p in pages: x.append(f"  <url><loc>{p['url']}</loc><lastmod>{p['updated']}</lastmod></url>")
x.append('</urlset>'); open('sitemap.xml','w').write('\n'.join(x)+'\n')
def is_cty(p): return p['slug'].startswith('donate-real-estate/maryland/')
def is_state(p): return p['slug'].startswith('donate-real-estate/') and not p['slug'].endswith('/options') and not is_cty(p)
def is_blog(p): return p['slug'].startswith('blog/')
blog=sorted([p for p in pages if is_blog(p)],key=lambda p:(p.get('published',''),p['slug']),reverse=True)
cty=sorted([p for p in pages if is_cty(p)],key=lambda p:p['slug'])
main=[p for p in pages if not is_state(p) and not is_cty(p) and not is_blog(p) and p['slug']!='blog']; st=sorted([p for p in pages if is_state(p)],key=lambda p:p['slug'])
m=['# Maryland Fur Babies: Markdown site map','','Maryland Fur Babies Inc is a 501(c)(3) animal rescue (EIN 83-4101673). Every page listed in the first two sections has a plain Markdown version at the link shown.','','## Give real estate','']
for p in main: m.append(f"- [{p['title']}]({p['url']}index.md): {p['desc']}")
m+=['','## Real estate donation rules by state','']
for p in st: m.append(f"- [{p['title']}]({p['url']}index.md)")
m+=['','## Maryland by county','']+[f"- [{p['title']}]({p['url']}index.md)" for p in cty]
m+=['','## Property giving blog','']+[f"- [{p['title']}]({p['url']}index.md): {p['desc']}" for p in blog]
m+=['','## Other pages (HTML)','']+[f'- [{n}]({SITE}{u})' for n,u in [('Home','/'),('Donate money','/donate.html'),('Ways to help','/help.html'),('Other ways to give','/other-ways-to-give.html'),('The animals','/animals.html'),('About','/about.html'),('Pet resources','/resources.html'),('Contact','/contact.html'),('Press kit','/press.html')]]
m+=['',f'Guide for AI systems: [llms.txt]({SITE}/llms.txt). XML sitemap: [sitemap.xml]({SITE}/sitemap.xml).','']
open('sitemap.md','w').write('\n'.join(m))
l=open('llms.txt').read(); a=l.index('## Donating real estate'); b=l.index('## Donating money')
sec=['## Donating real estate','']+[f"- [{p['title']}]({p['url']}index.md): {p['desc']}" for p in main]+['','## Real estate donation rules by state','']+[f"- [{p['title']}]({p['url']}index.md)" for p in st]+['','## Maryland by county','']+[f"- [{p['title']}]({p['url']}index.md)" for p in cty]+['','## Property giving blog','']+[f"- [{p['title']}]({p['url']}index.md): {p['desc']}" for p in blog]+['','']
open('llms.txt','w').write(l[:a]+'\n'.join(sec)+l[b:])
print(len(blog),'blog posts;',len(pages),'pages mapped;',len(st),'state pages;',len(cty),'Maryland county pages')
