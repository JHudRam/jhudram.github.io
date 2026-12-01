# Essay Publishing Specification

**Canonical instructions for any AI agent (or person) publishing an essay to
https://jakehramos.github.io/ from the repository `jakehramos/jakehramos.github.io`.**

Publishing an essay means **adding exactly one Markdown file** to `_posts/` on
the `main` branch in **one commit**. Everything else happens automatically:
the essay template, the design, the homepage listing, the permanent URL, and
deployment. You never write HTML, CSS, or homepage entries.

Version 2 of this specification. If anything here conflicts with a request, stop and ask the owner.

**Two stages, always:** (1) build a **private preview** and show it to the owner
(section 12); (2) publish **only after the owner replies `DEPLOY`**. Submitting
an essay authorizes a preview only, never publication.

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
_preview/               ← Private preview tools (section 12). NEVER modify.
drafts/                 ← Git-ignored, local only. Drafts and previews. NEVER commit.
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
- The site shows the date as "2027.03.04" (year.month.day), on the homepage
  list and on the essay page. Essays are listed newest first.
  Two essays with the same date are ordered by slug.

## 5. Permanent URLs (slugs)

Every essay is published at:

```
https://jakehramos.github.io/essays/<slug>/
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

Only after the owner has approved the preview by replying `DEPLOY` (section 12).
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
   `https://github.com/jakehramos/jakehramos.github.io/actions`
   (API: `GET /repos/jakehramos/jakehramos.github.io/actions/runs?head_sha=<commit sha>`).
   Wait until it completes. `conclusion: success` means the essay is live.
   Runs for earlier commits may show `cancelled`. That is normal: a newer run
   replaced them and checks their commits too.
2. If you can fetch web pages, confirm that
   `https://jakehramos.github.io/essays/<slug>/` loads and shows the title, and that
   the homepage `https://jakehramos.github.io/` lists it.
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
  `404.html`, `.github/`, `_preview/`, README/PUBLISHING/AGENTS/CLAUDE files and settings.
- Renaming or deleting any existing essay, or changing an existing slug.
- Changing the owner's wording, or adding any text the owner did not write.
- Creating HTML pages, writing CSS or inline styles, or editing the homepage.
- Metadata fields other than `title` and `author`.
- Force-pushing, rewriting history, creating branches or tags, or changing
  repository settings, workflows or permissions.
- Committing drafts, notes, credentials, tokens or personal data.
- Linking images or scripts from other websites.
- Publishing without the owner's explicit instruction to publish (`DEPLOY` after a preview).
- Pushing unpublished essays anywhere (branches, pull requests, gists, public URLs)
  before approval. Drafts stay in the git-ignored `drafts/` folder.


## 12. Private preview and approval (before every publish)

The preview uses the site's real templates, stylesheet and fonts, built with
the **same Jekyll version GitHub Pages uses** (pinned in `_preview/Gemfile`).
It runs on the computer Claude is working on. Nothing is uploaded.
`_preview/` starts with `_`, so it is never part of the website.

### One-time setup on a computer

- **Windows:** install Ruby 3.3 with DevKit
  (`winget install --id RubyInstallerTeam.RubyWithDevKit.3.3 --exact --scope user`),
  then run `python _preview/preview.py setup`.
- **Linux / cloud session:** install Ruby 3.3 and Bundler (for example
  `apt-get install -y ruby-full build-essential`), then run
  `python3 _preview/preview.py setup`.
- The repository's commit identity must be the noreply address:
  `git config user.name jakehramos` and
  `git config user.email 97527427+jakehramos@users.noreply.github.com`.

### Stage one: preview (on every essay submission)

1. `git pull`, then re-read this file. It may have changed.
2. Prepare the essay file exactly as in sections 3–6, but save it to
   `drafts/YYYY-MM-DD-slug.md`. `drafts/` is git-ignored and never committed.
   Owner-supplied images go in `drafts/` too.
3. Build: `python _preview/preview.py build drafts/<file>.md`
   (add `--image drafts/photo.jpg=assets/images/YYYY/name.jpg` for each image).
   This builds the current live site plus the new essay, runs the site's own
   validator, and refuses slugs that are already used.
4. Show the preview:
   - **Desktop app:** run `python _preview/preview.py serve` in the background and
     open `http://localhost:4000/essays/<slug>/` and `http://localhost:4000/` in
     Claude's built-in browser. Check both a desktop width and a phone width (375 px).
   - **Cloud session (no local browser):** publish `drafts/_build/site/` as a
     **private** Claude artifact, with `essays/<slug>/index.html` as the page and
     `assets/` alongside it. Do not share it.
5. Tell the owner, clearly marked **NOT YET PUBLISHED**:
   - title, date as it will display, proposed permanent URL
   - the complete essay text as it will appear
   - the essay-page and homepage previews
   - any validation or formatting issues, and anything you were unsure how to convert
6. Ask the owner to reply **`DEPLOY`** to publish. Anything else is not approval.
   If they ask for changes, edit the draft, rebuild, and ask again.

### Stage two: publish (only after `DEPLOY`)

1. `python _preview/preview.py check`: confirms that the essay and its images are
   byte-for-byte what was previewed, that the live site has not changed since,
   and that the slug is still unused. If it fails, rebuild the preview and ask again.
2. `python _preview/preview.py publish --approved`: switches to `main`, commits
   exactly the previewed files as `Publish: <Title>` (section 8), and pushes.
   **Run it once.** If the push fails, the script says so. Never commit the same
   essay twice.
3. `python _preview/preview.py verify`: waits for the live page, confirms the
   homepage lists it, and compares the live essay with the approved preview.
   Also check the workflow run (section 10).
4. Report: the status, title, date, live URL, that the homepage was updated, and
   that the text matches the approved preview. Never report success before
   `verify` succeeds.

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

**Result:** live at `https://jakehramos.github.io/essays/the-archive-and-the-feed/`,
listed first on the homepage, dated "2027.01.15".
