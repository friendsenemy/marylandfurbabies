# Maryland Fur Babies site: rules of record

Static site on GitHub Pages (repo `friendsenemy/marylandfurbabies`, branch `main`, direct commits). Site: https://marylandfurbabies.org

## Property-giving pages (added 2026-12-02)

Source text lives in `content/*.md`. Never edit the generated `index.html` / `index.md` by hand.

1. Edit or add `content/<path-with-__-for-slashes>.md` (front matter: title ≤60 chars, description 120–160, h1, eyebrow, intro, crumb, optional `parent: Name|/url/`, source_page, updated).
2. Run `python3 tools/build_give.py` (needs `pip install markdown`). It writes `/<path>/index.html` and a matching `/<path>/index.md`, with NGO + WebPage + BreadcrumbList + FAQPage schema built from the text.
3. Run `python3 tools/check_duplicates.py <new index.html>`. A score of 0.30 or more against any page is a FAIL: rewrite, never noindex.
4. Add the page to `sitemap.xml`, `sitemap.md`, `llms.txt` and the footer list in `tools/build_give.py`.
5. After pushing, ping IndexNow (key `924aa19d66a75fb793bc450e38d78881`, key file at the site root).

## State pages

The 50 state pages (Maryland is hand-written) come from `tools/states_a.txt` and `tools/states_b.txt`: one block per state with its own lead, two sections and two questions. To change a state, edit its block, then run `python3 tools/gen_states.py`, `python3 tools/build_give.py`, `python3 tools/update_maps.py` and the duplicate check on every page. Keep the shared closing text short: the highest pair score must stay under 0.25. Only state a transfer-tax rule you have confirmed; otherwise say it is confirmed with the recording office first.

## Getting pages to search engines

- `tools/update_maps.py` rebuilds `sitemap.xml`, `sitemap.md` and the property sections of `llms.txt` from the built pages.
- `.github/workflows/indexnow.yml` sends every sitemap URL to IndexNow on each push to main (Bing, Copilot and others). Google does not use IndexNow: it reads `sitemap.xml` once the site is verified in Search Console.

## Page rules

- Every page opens with `## The short answer`: one self-contained paragraph that answers the page's question and names Maryland Fur Babies and EIN 83-4101673.
- State or county pages must lead with facts specific to that place (real statute, office, tax or procedure). No shared boilerplate with a place name swapped in.
- Every factual claim about another organization comes from that organization's own page, with the date checked. No "best", no invented numbers, reviews or testimonials.
- Never quote a donor a deduction figure. Always say the donor orders and pays for the appraisal.
- Be honest about when donating is the wrong choice, and that some property is declined.
- Tax content is general information; keep the "not tax or legal advice" line.

## Privacy and voice (site-wide)

- The organization is the subject ("we feed street cat colonies"). No names of people, no family story, no street address: "Baltimore, Maryland" only.
- Donation asks never name a suggested amount.
- The rescue does not take intake, adoption or placement requests online; point people to county animal services.
- No sponsorship offers.

## Forms and tracking

- The property form posts to FormSubmit and lands in marylandfurbabies@gmail.com. Each page has a unique `source_page`.
- `assets/give.js` adds where the visitor came from (ad, AI assistant, referring site) to the email subject and hidden fields, and fires a `generate_lead` event. Never send form contents to any tracking tool.

## AI discovery files

- `robots.txt` allows all crawlers and points to `llms.txt` and `sitemap.md`.
- `llms.txt` must pass the llms.txt validator: only link items inside `##` sections.
- `.nojekyll` must stay, so the `.md` files are served as plain Markdown.

## Maryland county pages and expanded state pages (2026-12-03)

- `tools/md_counties.txt` holds one hand-written block per Maryland jurisdiction (23 counties and Baltimore City). `python3 tools/gen_md_counties.py` writes `content/donate-real-estate__maryland__<county>.md`; pages publish at `/donate-real-estate/maryland/<county>/`.
- `tools/states_more_a.txt` and `states_more_b.txt` add a third section, key facts and a third question to every state page. `gen_states.py` merges them.
- Build order: `gen_states.py`, `gen_md_counties.py`, `build_give.py`, `update_maps.py`, then `check_duplicates.py --all`. Nothing ships over 0.30.
- Tax sale months come from the SDAT tax sale schedule (dat.maryland.gov). Recheck each spring.
- No city or town pages. Towns are named inside their county page. A town page is added only when it has facts of its own.

## Google Ads (Ad Grants account 507-737-1142)

- The property inquiry thank-you page fires the account's existing conversion so bidding has a signal.
- Property keywords live in their own campaign because the donations campaign carries negatives (state names, "donate car") that would block them.

## Daily blog engine (started 2026-12-03)

- A scheduled task named "MFB daily blog engine" publishes 5 posts every weekday from `content-queue.md`, the same way the Pages of Purpose engine does. Its prompt is self-contained; this section is the readable copy.
- A post is `content/blog__<slug>.md` and publishes at `/blog/<slug>/` with a Markdown twin. Front matter adds `tag`, `published` and `parent: Blog|/blog/`. `source_page` is `blog-<short-name>` and unique.
- Build order with the blog: `gen_states.py`, `gen_md_counties.py`, `gen_blog_index.py`, `build_give.py`, `update_maps.py`, `check_duplicates.py`. The blog index, sitemap.xml, sitemap.md and llms.txt are regenerated, never hand-edited.
- One question per post. 1,100 words or more. Every tax or legal fact is checked against IRS or official sources during the run; if it cannot be confirmed, the number is left out.
- No near-duplicates: each post must score under 0.30 against every page, and no post repeats a question an existing page already answers.
- Each post links to at least two existing pages, and its pillar page gets one sentence linking back (surgical replace, asserted).
- One commit per post. Every push triggers `.github/workflows/indexnow.yml`, which sends every sitemap URL to IndexNow. Google reads the sitemap already submitted in Search Console.
- Public-content rules apply: no people's names, no family story, no street address, no suggested donation amounts, never name Goodstack, nothing we do not accept presented as accepted.
- The queue refills from Search Console queries and Google autocomplete when fewer than 5 `todo` rows remain.

## Blog review gate (required before every blog commit)

After a post passes the build and duplicate checks, review it as a separate, skeptical editor who did not write it (use a fresh subagent if one is available; otherwise re-read the built page top to bottom). Score it out of 100 and publish only at 85 or higher with zero blocking issues. If it fails, fix it and review again; after two failed reviews, drop the post and leave the row `todo`.

| Category | Max | What earns the points |
|---|---|---|
| Content quality | 30 | Answers the one question fully, says something the top search results leave out, has a worked example, tells the reader when not to donate |
| Search fit | 25 | Title and H1 match the query, short answer stands alone, clear headings, two or more internal links, no topic overlap with another page |
| Trust | 15 | Every number, form, deadline and case traced to an official source opened during this run; honest limits stated |
| Technical | 15 | Front matter valid, 4 questions, table renders, form present, links resolve, word count met |
| AI answer readiness | 15 | Short answer quotable on its own, questions phrased the way people ask, facts stated as plain sentences, Markdown twin built |

Blocking issues (any one fails the post regardless of score): a number or citation that could not be re-found in its source; anything presented as accepted that we do not accept; a person's name, street address, phone number or suggested donation amount; a sentence that reads as tax or legal advice to the individual reader; overlap score of 0.30 or more.

Fact check: for each figure and citation in the post, reopen the source page and confirm the figure is there. Put the score and the number of facts checked in the run report.


## Form spam protection (2026-12-05)

- The property form (FormSubmit) has `_captcha` set to `true`: after pressing Send, visitors pass a Google reCAPTCHA check on FormSubmit's page before the message is delivered. Never set it back to `false`.
- A `_blacklist` hidden field lists spam phrases; FormSubmit silently drops any submission containing one. Both live in `form()` in `tools/build_give.py`, so every rebuilt page carries them.
- The hidden `_honey` field stays as a second trap.
