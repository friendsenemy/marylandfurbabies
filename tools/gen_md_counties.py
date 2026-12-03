#!/usr/bin/env python3
"""Turn tools/md_counties.txt into content/donate-real-estate__maryland__<county>.md (24 Maryland jurisdictions).
Every block is written by hand for that county; only a short shared tail is added. Run before tools/build_give.py."""
import re
UPDATED = '2026-12-03'
out = []
for b in open('tools/md_counties.txt', encoding='utf-8').read().split('\n=== '):
    b = b.replace('=== ', '', 1).strip() if b.startswith('=== ') else b.strip()
    if not b: continue
    head, rest = b.split('\n', 1)
    name, slug, seat, sale, towns = [x.strip() for x in head.split('|')]
    hook = re.search(r'^HOOK: (.+)$', rest, re.M).group(1)
    lead = re.search(r'^LEAD: (.+)$', rest, re.M).group(1)
    secs = re.findall(r'^## (.+)\n(.+)$', rest, re.M); qas = re.findall(r'^Q: (.+)\nA: (.+)$', rest, re.M)
    assert len(secs) == 2 and len(qas) == 2, name
    city = slug == 'baltimore-city'
    title = f'Donate Real Estate in {name}, MD | Local Charity'
    if len(title) > 60: title = f'Donate Real Estate in {name}, MD'
    desc = f'{hook} Donate a house or land in {name}, Maryland to a local 501(c)(3).'
    if len(desc) > 160: desc = f'{hook} Donate {name}, MD property to a local 501(c)(3).'
    if len(desc) > 160: desc = f'{hook} Donate property to a Maryland 501(c)(3).'
    if len(desc) < 120: desc += ' Free title review first.'
    assert 120 <= len(desc) <= 160 and len(title) <= 60, (name, len(desc), len(title))
    wills = 'Baltimore City' if city else seat
    sale_txt = sale if sale[0].islower() else f'Usually {sale}'
    md = f"""---
title: {title}
description: {desc}
h1: Donating a house or land in {name}, Maryland.
eyebrow: {name}, Maryland
intro: {hook} Maryland Fur Babies is a Maryland 501(c)(3) animal rescue and accepts property throughout {name}.
crumb: {name}
parent: Donate real estate|/donate-real-estate/
parent2: Maryland|/donate-real-estate/maryland/
source_page: re-md-{slug}
updated: {UPDATED}
---

## The short answer

{lead} Maryland Fur Babies Inc, a Maryland 501(c)(3) animal rescue (EIN 83-4101673), accepts houses, land and commercial property in {name} after a free review of the title, taxes and liens.

[[FORM]]

## {secs[0][0]}

{secs[0][1]}

## {secs[1][0]}

{secs[1][1]}

## {name} records

| | |
|---|---|
| Deeds recorded with | Clerk of the Circuit Court, {seat} |
| Estates opened with | Register of Wills, {wills} |
| County tax sale | {sale_txt}, per the state's published schedule |
| Places we hear from | {towns} |

The statewide rules on intake sheets, lien certificates and transfer tax are on our [Maryland real estate donation page](/donate-real-estate/maryland/). Federal deduction rules are on the main [real estate donation page](/donate-real-estate/).

## Common questions

### {qas[0][0]}

{qas[0][1]}

### {qas[1][0]}

{qas[1][1]}
"""
    open(f'content/donate-real-estate__maryland__{slug}.md', 'w', encoding='utf-8').write(md)
    out.append((name, slug))
print(len(out), 'Maryland county files written')
open('tools/md-counties.json', 'w').write(__import__('json').dumps(out))
