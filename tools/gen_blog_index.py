#!/usr/bin/env python3
"""Write content/blog.md (the /blog/ index) from every content/blog__*.md post. Run before build_give.py."""
import glob, datetime
posts = []
for path in glob.glob('content/blog__*.md'):
    raw = open(path, encoding='utf-8').read(); fm = raw.split('---\n', 2)[1]
    m = dict(l.split(': ', 1) for l in fm.strip().splitlines())
    posts.append((m.get('published', m['updated']), path[len('content/blog__'):-3], m))
posts.sort(reverse=True)
newest = posts[0][0] if posts else datetime.date.today().isoformat()
out = [f"""---
title: Property Giving Blog | Maryland Fur Babies
description: Plain answers about donating a house, land or other real estate to charity: deadlines, mortgages, appraisals, taxes and what charities really accept.
h1: The property giving blog.
eyebrow: Blog
intro: Short, plain answers to the questions people ask before they give a house or land to charity. Written by a small animal rescue that accepts real estate in all 50 states.
crumb: Blog
source_page: blog
updated: {newest}
---

## The short answer

This blog answers one real question per post about donating real estate to charity, from tax deadlines to what happens to a house after you give it. There are {len(posts)} posts so far, newest first. To start a gift, use the [real estate donation page](/donate-real-estate/).

## All posts
"""]
for d, slug, m in posts:
    out.append(f"### [{m['h1']}](/blog/{slug}/)\n\n{m.get('tag', 'Guide')} · {d}. {m['description']}\n")
open('content/blog.md', 'w', encoding='utf-8').write('\n'.join(out))
print(len(posts), 'posts in blog index')
