# Essay Publishing Specification

**Canonical instructions for any AI agent (or person) publishing an essay to
https://jhudram.github.io/ from the repository `JHudRam/jhudram.github.io`.**

Publishing an essay means **adding exactly one Markdown file** to `_posts/` on
the `main` branch in **one commit**. Everything else happens automatically:
the essay template, the design, the homepage listing, the permanent URL, and
deployment. You never write HTML, CSS, or homepage entries.

Version 1 of this specification. If anything here conflicts with a request, stop and ask the owner.

---

## 1. Input you will receive

The owner provides an essay in this format:

```
Title: <the essay title>
Date: <the publication date>
Essay:
<the complete essay text>
```

- **Title** (required): used exactly as written.
- **Date** (required): the publication date. See section 4.
- **Essay** (required): everything after the `Essay:` line, to the end of the message.
- **Author** (optional, rare): only if the owner says someone else wrote the essay.

If Title or Essay is missing or empty, **ask the owner; never invent one.**
If Date is missing, ask. The owner may write `Date: today` (see section 4).

## 2. Repository structure (what matters to you)

```
_posts/                 ← THE ONLY PLACE ESSAYS GO. One .md file per essay.
assets/images/YYYY/     ← Images used in essays (optional), by publication year.
PUBLISHING.md           ← This specification.
_layouts/ assets/css/ assets/fonts/ _config.yml index.html about.md 404.html
.github/ README.md AGENTS.md CLAUDE.md   ← Site machinery. NEVER modify.
```

## 3. The essay file

### Location and name

```
_posts/YYYY-MM-DD-slug.md
```

- `YYYY-MM-DD` is the publication date, zero-padded (e.g. `2027-01-05`).
- `slug` is the permanent URL name (section 5).
- The file name, not the title, determines the URL.

### Exact file format

```markdown
---
title: "The Essay Title"
---

First paragraph of the essay.

Second paragraph.
```

Rules (enforced automatically, see section 9):

- Line 1 is exactly `---`. Then the metadata lines. Then a line with exactly `---`.
- Each metadata line is `key: "value"`. The value is **always in double quotes**.
  A double quote inside a value is written `\"`, and a backslash as `\\`.
  Example: `title: "On \"Saying\" Things"`.
- One blank line, then the essay body in Markdown.
- UTF-8 text. End the file with a single newline.

### Metadata fields

| Field | Required | Meaning |
|---|---|---|
| `title` | **Yes** | The display title, exactly as given by the owner. At most 200 characters, on one line, with no `<` or `>`. Straight quotes and apostrophes are displayed as curly ones automatically. |
| `author` | No | Only when the essay is by someone other than Jake Ramos. It shows a "By …" line. Omit it otherwise; the site author defaults to Jake Ramos. |

**No other fields are allowed.** In particular, never add `layout`, `permalink`,
`slug`, `date`, `published`, `categories` or `tags`. The publication date comes
only from the file name, and the template and URL are applied automatically.

## 4. Publication dates

- Convert the owner's Date to `YYYY-MM-DD` for the file name. It is a **calendar
  date with no time zone conversion**: "March 4, 2027" → `2027-03-04`.
- Accept clear formats: `2027-03-04`, `March 4, 2027`, `4 March 2027`, `Mar 4 2027`.
- **Ambiguous numeric dates such as `03/04/2027`: ask the owner.** Never guess.
- `Date: today` means today's date **in the owner's local time zone**. If you
  don't know it, ask.
- The date must be a real calendar date, from 1900 up to today. Future dates are rejected.
- The site displays the date as "March 4, 2027". Essays are listed newest first.
  Two essays with the same date are ordered by slug.

## 5. Permanent URLs (slugs)

Every essay is published at:

```
https://jhudram.github.io/essays/<slug>/
```

Derive the slug from the title:

1. Lowercase the title.
2. Replace accented letters with plain ones (é → e, ß → ss) and `&` with `and`.
3. Remove apostrophes and quotation marks (`Don't` → `dont`).
4. Replace every run of other characters (spaces, punctuation) with one hyphen.
5. Trim hyphens from both ends. If longer than 80 characters, cut at a word boundary.
6. **Check uniqueness:** list `_posts/`. If any existing file ends in
   `-<slug>.md`, append `-2` (or `-3`, …) until the slug is unique.

Examples: `The Archive & the Feed` → `the-archive-and-the-feed`.
`Why "Old" Ideas Return: A Note` → `why-old-ideas-return-a-note`.

**URLs are permanent.** Once published, a file's slug must never change, even if
the title is later revised. Never rename or delete an existing essay file.

## 6. Preserving the original writing

The owner's words are the record. **Reproduce the essay text exactly:** every word,
spelling, punctuation mark, capitalization, number, quote style, and paragraph
break. Do not edit, correct, summarize, "improve", reformat for style, add
headings, add a conclusion, or translate.

You may only make these **structural** conversions to Markdown:

| In the pasted essay | Write in the file |
|---|---|
| Paragraphs | One blank line between paragraphs; each paragraph on a single line or wrapped, never with leading spaces |
| A clear section heading (a short line on its own, styled or marked as a heading) | `## Heading` (`###` for a sub-heading). Never `#`: the title is already the page's main heading. |
| Italic / bold text (if visibly marked, e.g. *word*, _word_, or rich-text formatting) | `*italic*` / `**bold**` |
| A quoted passage set apart from the text | `> quoted text` (prefix every line of it) |
| A link | `[link text](https://full.url)` |
| Bulleted / numbered list | `- item` / `1. item` |
| Footnote markers and notes, e.g. `text.[1]` … `[1] The note.` | `text.[^1]` … `[^1]: The note.` (notes at the very end, each on its own line) |
| A section break (`***`, `* * *`, `#`, `---` on its own line) | `---` on its own line, with blank lines around it |
| Lines that must break without a new paragraph (poetry, addresses) | End each such line with a backslash `\` |

- **If the essay's first line repeats the Title exactly, omit that line.** The
  template already shows the title.
- If the structure of something is unclear, keep it as a plain paragraph and tell the owner.

### Special characters

Markdown and the site's builder give a few characters special meaning. Escape
them only when they would otherwise be misread, and never change the visible text:

- A paragraph that starts with a number and period but is not a list
  (`1984. That year…`): write `1984\. That year…`
- A paragraph that starts with `#`, `>`, `-`, `+` or `*` as ordinary text: put a
  backslash before that first character.
- `{{` or `{%` anywhere in the essay (rare): wrap the **entire** essay body in
  `{% raw %}` on the first body line and `{% endraw %}` on the last.
- `<` followed by a letter, as ordinary text (e.g. `<placeholder>`): write `&lt;`.
- Straight quotes `"` `'` and dashes are rendered typographically (curly quotes;
  `--` becomes –, `---` becomes —). Keep them exactly as the owner wrote them.

### Images (optional)

Only if the owner supplies image files:

- Commit each image to `assets/images/<YYYY>/<short-lowercase-name>.<ext>`
  (jpg, png, webp, gif or svg; under about 1 MB each) **in the same commit** as the essay.
- Insert it in the essay as `![Description of the image](/assets/images/2027/name.jpg)`.
- **Caption:** put the caption in italics on the line **directly below** the image,
  with no blank line between them:
  ```markdown
  ![Description of the image](/assets/images/2027/name.jpg)
  *The caption text.*
  ```
- Never link to images hosted on other websites. The site blocks them.

**Never use raw HTML** for layout or styling. `<script>`, `<iframe>`, `<style>`,
`<form>`, event handlers and `javascript:` links are rejected automatically.

## 7. How the template is applied (automatic, for your understanding)

- Every file in `_posts/` automatically uses the essay template `_layouts/essay.html`
  inside the site frame `_layouts/default.html` (set in `_config.yml`).
- The template places the title (centred), the optional "By" line, the date (small
  capitals) and the body, then the newer, older and all-essays links.
- All typography, spacing, column width, headings, quotations, links, captions,
  footnotes and colours come from `assets/css/main.css`.
- The homepage (`index.html`) lists every essay automatically, newest first.
- **You do none of this.** Supplying the file is the whole job.

## 8. Committing

Commit **directly to `main`** through your authorized GitHub access:

- **Exactly one commit per essay**, containing the essay file plus its images, if any.
  If your tool can only commit one file at a time, commit each image first and
  the essay file last, each with the same `Publish:` message.
- Commit message: `Publish: <Title>`, e.g. `Publish: The Archive and the Feed`.
- A `Publish:` commit may only **add** new files under `_posts/` or `assets/images/`.

**Corrections to an already published essay** (only when the owner asks):

- Edit the existing file in place. Never rename it, because the URL must not change.
- Commit message: `Revise: <Title>`. A `Revise:` commit may only modify files in
  `_posts/` and add or modify files in `assets/images/`.

## 9. Automatic validation and deployment

Each push to `main` runs the **"Validate and deploy site"** workflow
(`.github/workflows/pages.yml`):

1. **Validate** (`.github/scripts/validate_essays.py`) checks:
   - the file name and slug format, and that the date is real
   - required and allowed metadata, and correct quoting
   - that no two essays share a URL
   - that the body is not empty
   - footnote references and definitions match
   - image paths exist and images are stored locally
   - that there is no forbidden HTML and no stray `{{` or `{%`
   - that `Publish:` and `Revise:` commits touched only permitted files
2. **Build** the site with Jekyll.
3. **Deploy** to GitHub Pages, usually 1–2 minutes after the commit.

**If validation or the build fails, nothing is deployed** and the previous site stays
live. The workflow log lists every problem.

## 10. Verifying publication

After committing:

1. Check the workflow run for your **last** commit:
   `https://github.com/JHudRam/jhudram.github.io/actions`
   (API: `GET /repos/JHudRam/jhudram.github.io/actions/runs?head_sha=<commit sha>`).
   Wait until it completes. `conclusion: success` means the essay is live.
   Runs for earlier commits may show `cancelled`. That is normal: a newer run
   replaced them and checks their commits too.
2. If you can fetch web pages, confirm that
   `https://jhudram.github.io/essays/<slug>/` loads and shows the title, and that
   the homepage `https://jhudram.github.io/` lists it.
3. Report to the owner:
   - the essay URL
   - the file path
   - the commit link
   - the verification result
   If you could not verify, say so and give the owner the Actions link to check.

**If the run failed:** read the validation errors in the log, fix only the essay
file with a new `Revise:` commit, and verify again. Never alter site files to make
validation pass. If you can't fix it, report the errors to the owner.

## 11. Prohibited actions

- Modifying, renaming or deleting anything outside `_posts/` and `assets/images/`.
  That includes templates, CSS, fonts, `_config.yml`, `index.html`, `about.md`,
  `404.html`, `.github/`, README/PUBLISHING/AGENTS/CLAUDE files and settings.
- Renaming or deleting any existing essay, or changing an existing slug.
- Changing the owner's wording, or adding any text the owner did not write.
- Creating HTML pages, writing CSS or inline styles, or editing the homepage.
- Metadata fields other than `title` and `author`.
- Force-pushing, rewriting history, creating branches or tags, or changing
  repository settings, workflows or permissions.
- Committing drafts, notes, credentials, tokens or personal data.
- Linking images or scripts from other websites.
- Publishing without the owner's explicit instruction to publish.

---

## Complete example

**Owner's input:**

```
Title: The Archive and the Feed
Date: January 15, 2027
Essay:
The feed is built to be forgotten. The archive is built to be found.

Every system of record makes a promise about time. A newspaper promises
that today matters; a library promises that yesterday still does.[1]

The Long Now

> We are as gods and might as well get good at it.

What would it mean to write for the archive instead?

[1] This distinction comes from a conversation in 2019.
```

**File created:** `_posts/2027-01-15-the-archive-and-the-feed.md`

```markdown
---
title: "The Archive and the Feed"
---

The feed is built to be forgotten. The archive is built to be found.

Every system of record makes a promise about time. A newspaper promises
that today matters; a library promises that yesterday still does.[^1]

## The Long Now

> We are as gods and might as well get good at it.

What would it mean to write for the archive instead?

[^1]: This distinction comes from a conversation in 2019.
```

**Commit message:** `Publish: The Archive and the Feed`

**Result:** live at `https://jhudram.github.io/essays/the-archive-and-the-feed/`,
listed first on the homepage, dated "January 15, 2027".
