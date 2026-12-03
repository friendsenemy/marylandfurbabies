#!/usr/bin/env python3
"""Turn tools/states_a.txt + states_b.txt into content/donate-real-estate__<state>.md files.
Each state block carries its own lead, two sections and two questions, plus a third section, key facts and a third question from tools/states_more_*.txt; only a short shared tail is added.
Run before tools/build_give.py."""
import re, glob
UPDATED = '2026-12-03'
def blocks():
    for f in ('tools/states_a.txt', 'tools/states_b.txt'):
        for b in open(f, encoding='utf-8').read().split('\n=== '):
            b = b.replace('=== ', '', 1).strip() if b.startswith('=== ') else b.strip()
            if b: yield b
MORE = {}
for f in ('tools/states_more_a.txt', 'tools/states_more_b.txt'):
    for b in open(f, encoding='utf-8').read().split('\n=== '):
        b = b.replace('=== ', '', 1).strip() if b.startswith('=== ') else b.strip()
        if not b: continue
        h, r = b.split('\n', 1)
        sl, units, inc, cp = [x.strip() for x in h.split('|')]
        sec = re.findall(r'^## (.+)\n(.+)$', r, re.M); qa = re.findall(r'^Q: (.+)\nA: (.+)$', r, re.M)
        assert len(sec) == 1 and len(qa) == 1, sl
        MORE[sl] = (units, inc, cp, sec[0], qa[0])
out = []
for b in blocks():
    head, rest = b.split('\n', 1)
    name, slug, hook = [x.strip() for x in head.split('|')]
    lead = re.search(r'^LEAD: (.+)$', rest, re.M).group(1)
    secs = re.findall(r'^## (.+)\n(.+)$', rest, re.M)
    qas = re.findall(r'^Q: (.+)\nA: (.+)$', rest, re.M)
    assert len(secs) == 2 and len(qas) == 2, name
    short = 'Washington DC' if slug == 'district-of-columbia' else name
    place = 'Washington, DC' if slug == 'district-of-columbia' else name
    title = f'Donate Real Estate in {short} | Deed & Tax Rules'
    desc = f'{hook} How to donate a house or land in {place} to a 501(c)(3) animal rescue.'
    if len(desc) > 160: desc = f'{hook} Donate {place} property to a 501(c)(3) animal rescue.'
    if len(desc) < 120: desc += ' Free title review first.'
    assert 120 <= len(desc) <= 160 and len(title) <= 60, (name, len(desc), len(title))
    units, inc, cp, xsec, xqa = MORE[slug]
    inc_txt = inc if inc.startswith('Yes') else (inc + ', so there is no state deduction for a gift')
    extra = f"""## {xsec[0]}

{xsec[1]}

## {place} at a glance

| | |
|---|---|
| Where deeds are kept | {units} |
| State income tax | {inc_txt} |
| Community property state | {cp} |

"""
    md = f"""---
title: {title}
description: {desc}
h1: Donating real estate in {place}: what the deed rules require.
eyebrow: {short} real estate donations
intro: {hook} Maryland Fur Babies, a 501(c)(3) animal rescue, accepts {place} property.
crumb: {short}
parent: Donate real estate|/donate-real-estate/
source_page: re-{slug}
updated: {UPDATED}
---

## The short answer

{lead} Maryland Fur Babies Inc, a 501(c)(3) animal rescue (EIN 83-4101673), accepts {place} houses, land and commercial property after a free title review.

[[FORM]]

## {secs[0][0]}

{secs[0][1]}

## {secs[1][0]}

{secs[1][1]}

{extra}## Next step

Send the address or parcel number with the form above. We check ownership, taxes and liens at no cost and reply in writing. The federal deduction rules are on our main [real estate donation page](/donate-real-estate/), and other routes are in [six ways to donate real estate, compared](/donate-real-estate/options/).

## Common questions

### {qas[0][0]}

{qas[0][1]}

### {qas[1][0]}

{qas[1][1]}

### {xqa[0]}

{xqa[1]}
"""
    open(f'content/donate-real-estate__{slug}.md', 'w', encoding='utf-8').write(md)
    out.append((place, slug))
print(len(out), 'state files written')
