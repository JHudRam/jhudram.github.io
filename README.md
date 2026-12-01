# jakehramos.github.io

The source for a personal website where essays are published and archived.

- **Live site:** https://jakehramos.com/
- **Repository:** https://github.com/jakehramos/jakehramos.github.io

**Status:**
- Phase 1 (technical foundation) is complete.
- Phase 2 (architecture and content management) is complete.
- Phase 3 (visual design and reading experience) is complete.
- Phase 4 (conversational publishing) is complete: see `PUBLISHING.md` and section 13.
- Phase 5 (private preview and approval before publishing) is complete: see `PUBLISHING.md` section 12.
- No essays are published yet.

---

## 1. Technology choices

| Concern | Choice | Why |
|---|---|---|
| Essays | One Markdown (`.md`) file per essay | Plain text that's readable without any software, now and decades from now. |
| Site generator | Jekyll, run by GitHub Pages itself | Built into GitHub Pages. Nothing to install or maintain, and no build scripts. |
| Templates | Three small HTML files in `_layouts/` | Kept separate from the writing, so the design can change without touching essays. |
| Styling | One plain CSS file, no frameworks | Every design setting sits at the top of the file. Nothing to compile. |
| Typeface | EB Garamond, stored in the repository | Classic book type. Free (SIL Open Font License). No outside font service. |
| Version control | Git, hosted on GitHub | The full history of every change and an easy way to undo changes. Portable to any host. |
| Hosting | GitHub Pages | Free, HTTPS included, supports custom domains, and needs no servers or databases. |
| Deployment | One GitHub Actions workflow: validate → build → deploy | A malformed essay is stopped before it can go live. It uses only GitHub's own official steps. |
| Publishing | Claude (or any AI agent) adds one file, following `PUBLISHING.md` | Publishing by conversation, with no CMS, dashboard or extra service. |
| Drafts | A private OneDrive folder, outside the repository | Unpublished writing never enters the public repository. |
| Third-party dependencies | None added | Jekyll and its Markdown converter are provided and updated by GitHub. The validator uses only Python's standard library. |

There's no database, backend server, login system, API or JavaScript.

**Why Jekyll:** it's the site generator GitHub Pages supports natively, built with
GitHub's own official build step. If the site ever moves elsewhere, the Markdown
essays move with it unchanged. Most other site generators can read this format.

## 2. Repository structure

```
.
├── _posts/                  THE ESSAYS. One Markdown file per published essay.
│   └── 2027-01-15-on-memory.md   (example name: date + slug)
├── _layouts/                Page templates (HTML structure)
│   ├── default.html         Shared frame for every page (head, site name, menu)
│   ├── essay.html           Essay page: title, date, content, link back home
│   └── page.html            Simple page (About, 404): title and content
├── assets/
│   ├── css/main.css         THE DESIGN: all colours, type and layout
│   ├── css/paper-grain.svg  Faint paper texture (tiny, generated, no image file)
│   ├── fonts/               EB Garamond font files + their licence (OFL.txt)
│   └── images/              Images used in essays
├── index.html               Homepage: the automatic list of all essays
├── about.md                 The About page (edit the text here)
├── 404.html                 "Page not found" page
├── _config.yml              Site settings (title, author, URL format, Markdown options)
├── .github/
│   ├── workflows/pages.yml  Deployment: validate → build → deploy
│   └── scripts/validate_essays.py   The essay checks (Python standard library only)
├── _preview/                Private preview tools (pinned Jekyll, preview.py). Never published.
├── PUBLISHING.md            Canonical essay-publishing specification for AI agents
├── AGENTS.md / CLAUDE.md    Short pointers that AI tools read automatically
├── .gitignore               Files Git must never commit
├── .gitattributes           Keeps line endings consistent across operating systems
└── README.md                This document
```

README, PUBLISHING, AGENTS and CLAUDE files are excluded from the website.

Folders starting with `_` are Jekyll's working folders and are never published
directly. `.gitkeep` files are empty placeholders that keep empty folders in Git.

## 3. How the website works

### Homepage (`/`)
Lists every essay in `_posts/`, newest first, as title and date (YYYY.MM.DD). Each title links
to the essay. The list is generated automatically on every publish, so it's
never edited by hand.

### Essay pages (`/essays/<slug>/`)
Each essay file automatically becomes a page showing the title, publication
date, full content, and an "All essays" link back to the homepage. The site name at the top of every page also links home.

### Permanent addresses
An essay's address is taken from its **file name**, not its title:

```
_posts/2027-01-15-on-memory.md   →   https://jakehramos.com/essays/on-memory/
```

- Editing the **title** or **content** never changes the address (title change verified in testing).
- Changing the **date** in the file name never changes the address either.
- **Never rename the slug part** of a published essay's file name, or delete a
  published essay, unless you accept that existing links to it will break.
- Each slug must be unique across the whole archive.
- Addresses don't include the domain, so they carry over unchanged to a custom domain.

### About and 404 pages
- `/about/` comes from `about.md`. Edit the text below the `---` lines to change it.
- `404.html` is shown automatically for any address that doesn't exist.

## 4. Design system

**Concept:** the site should read like a well-made book or a preserved archive:
warm paper, dark ink, classic book typography and generous margins. It's
restrained, timeless and readable, not a costume of old age.

All design settings are **tokens** (named values) at the top of
`assets/css/main.css`. Change a value there and it changes everywhere.

| Token | Value | Role |
|---|---|---|
| `--paper` | `#f2ead8` | Page background (warm aged paper) |
| `--ink` | `#211c16` | Body text (warm near-black, contrast 14.1:1) |
| `--ink-muted` | `#6a5c4c` | Dates, labels, section breaks (sepia, 5.4:1) |
| `--accent` | `#6e2f1f` | Links and footnote numbers: a muted "rubric" red-brown (8.4:1) |
| `--rule` / `--rule-strong` | `#cbbd9f` / `#a8977a` | Hairline dividers, quotation rule, link underlines |
| `--font-text` | EB Garamond, then Garamond, Palatino, Georgia | One typeface family for everything |
| `--text-size` | 19px on phones, rising to 22px on large screens | Body size, scales smoothly |
| `--leading` | 1.6 | Line spacing |
| `--measure` | 31em (about 65–70 characters per line) | Reading column width |

All text colours meet the WCAG AA contrast standard, and body text meets the stricter AAA level.

**Reusable patterns** (CSS class names):
- `.caps`: letter-spaced small capitals, used for the site name, menu and labels.
- `.wrap`: the centred reading column.
- `.entry` / `.page`: an essay / a simple page. Each has an `.entry-header` (centred title,
  date, short rule) and a `.prose` body.
- `.prose`: everything written in Markdown. It styles headings, quotations, lists,
  footnotes, images, tables and code.
- `.essay-list`: the homepage list (title left, date right as YYYY.MM.DD, ruled rows).
- `.entry-nav`: the "All essays" link at the end of an essay.

**Typographic conventions:**
- Every page, essays included, uses spaced paragraphs: a blank line between
  paragraphs and no first-line indent.
- Numbers in running text use old-style figures (they sit like lower-case letters).
  Tables use even-height, aligned figures.
- A section break (`---` in Markdown) appears as three spaced asterisks.
- `##` headings are upright, `###` headings italic, `####` headings small capitals.
- Footnote numbers appear in the accent colour. Footnotes sit below a hairline in a smaller
  size, each with a ↑ link back to the text.

**Kept deliberately subtle** (to avoid gimmickry):
- **Paper texture:** a faint, computer-generated grain at about 3% strength, barely
  visible and never behind the text as a pattern. There are no stains, burnt edges, torn
  paper or vignettes.
- **Rubric colour:** the red-brown of medieval rubrication is used only for links and
  footnote numbers, and muted so it reads as dark brown at a glance.
- **Small capitals:** only for the site name, menu and labels. Never whole headings.
- **Ornament:** none beyond short hairline rules and the three-asterisk break.
  No fleurons, drop caps or decorative borders.
- **Typeface:** Garamond is a 16th-century *book* face, not a "medieval" blackletter
  or script. Historical letterforms in the font (long s, swashes, old ligatures)
  were removed from the font files on purpose.

**Fonts:** `assets/fonts/` holds EB Garamond (roman and italic, weights 400–700),
trimmed to Latin and Latin Extended characters. The trimmed files keep small capitals,
old-style numerals and fractions. Source: Google Fonts' official repository,
licensed under the SIL Open Font License (see `OFL.txt`). The upright font is
146 KB and the italic 130 KB. Browsers download them once and cache them.

**Accessibility:** a "Skip to content" link appears for keyboard users, links show
visible focus outlines, the current menu item is announced to screen readers,
and text can be enlarged freely. There's also a simple print style.

## 5. Publishing workflow

### Writing drafts (private)
Drafts live in **`C:\Users\Jake Ramos\OneDrive\Documents\Essay Drafts`**. That folder is
private, synced by OneDrive to your other computers, and is not part of the
website. It contains `_TEMPLATE.md` to copy for each new essay.

### Publishing through Claude (the normal way)
Give Claude, with GitHub access to this repository, a message like this:

```
Publish this essay to my website, following PUBLISHING.md in jakehramos/jakehramos.github.io.

Title: The Archive and the Feed
Date: January 15, 2027
Essay:
<paste the finished essay here>
```

Claude creates the essay file, commits it, and reports back the live address.
**`PUBLISHING.md` is the complete specification**, covering the file format, dates,
permanent URLs, how the text is preserved, commit rules, verification and
prohibited actions. Any AI agent with GitHub access can follow it.

### Essay file format (summary; full rules in PUBLISHING.md)
```markdown
---
title: "The Essay Title"
---

The essay text, in Markdown.
```

- **File name:** `_posts/YYYY-MM-DD-slug.md`. The date is the publication date;
  the slug becomes the permanent address `/essays/<slug>/`.
- **`title`** (required), in double quotes. `author` is optional, only for guest essays.
- Nothing else is needed. The template is applied automatically.

### Publishing by hand (alternative)
1. Copy the finished draft into `_posts/` and name it `YYYY-MM-DD-slug.md`.
2. Check it (optional): `python .github/scripts/validate_essays.py`
3. Publish it:
   ```powershell
   cd "C:\Users\Jake Ramos\Projects\jhudram.github.io"
   git pull
   git add _posts/2027-01-15-on-memory.md
   git commit -m "Publish: On Memory"
   git push
   ```
4. Within 1–2 minutes, the essay is live at its address and listed on the homepage.

Updating an essay works the same way: edit the file in `_posts/` (never rename it),
then commit with a message starting `Revise:` and push.

**Private preview:** before anything is published, Claude builds the essay with
the same Jekyll version GitHub Pages uses and shows you the essay page and the
homepage. Nothing is published until you reply `DEPLOY`. The preview tools live in
`_preview/` (never part of the website). Drafts stay in the git-ignored `drafts/`
folder. One-time setup per computer: Ruby 3.3, then `python _preview/preview.py setup`
(details in `PUBLISHING.md` section 12).

### Supported formatting (Markdown)

| You write | You get |
|---|---|
| `## Heading` / `### Subheading` | Section headings (the essay title is already the top-level heading) |
| `*italic*`, `**bold**` | *italic*, **bold** |
| `[text](https://example.com)` | A hyperlink |
| `> quoted text` | A block quotation |
| `A claim.[^1]` and later `[^1]: The note.` | A numbered footnote, collected at the end |
| `![description](/assets/images/2027/photo.jpg)` | An image (store the file in `assets/images/`) |
| An image line, then `*Caption*` on the very next line | An image with a centred caption beneath it |
| `- item` / `1. item` | Bulleted / numbered lists |
| `---` on its own line | A horizontal divider |
| Straight quotes `"` and `'`, `--`, `---` inside a sentence | Curly quotes, en dash (–), em dash (—) |

Tables and inline `code` are also supported.

**Images must be stored in this repository** (`assets/images/`). The site's
security policy blocks images loaded from other websites. This is deliberate,
because it means the archive never depends on another site staying online.

### Images
Put image files in `assets/images/`, organized by year (for example
`assets/images/2027/`). Use short, lowercase, hyphenated file names. Keep images
reasonably small (under about 1 MB each). The whole site has a 1 GB limit.

### Working from another computer
GitHub holds the master copy of everything published. Only work that has been
**committed and pushed** is saved there. Drafts follow you through OneDrive.

- **No setup (any browser):** on github.com, open the repository and press the
  `.` key. This opens a full editor (github.dev). Commits made there go live
  just like a push.
- **Full setup on a new computer:** install Git and the GitHub CLI, sign in with
  `gh auth login`, then run `gh repo clone jakehramos/jakehramos.github.io`.
- **Golden rule:** run `git pull` before you start, and `git push` when you finish.

**Everything committed is public forever**, even if deleted later, because it stays
in the history. Run `git status` before every commit.

## 6. How hosting and deployment work

1. The `main` branch on GitHub is the **production source of truth**.
2. Every push to `main` runs the workflow **"Validate and deploy site"**
   (`.github/workflows/pages.yml`, visible under the repository's **Actions** tab):
   1. **Validate:** `.github/scripts/validate_essays.py` checks every essay
      (the full list of checks is in PUBLISHING.md, section 9).
   2. **Build:** GitHub's official Jekyll build step creates the site.
   3. **Deploy:** GitHub's official deploy step publishes it, usually 1–2 minutes after the push.
3. If validation or the build fails, **nothing is deployed** and the previous
   version stays live. The failure shows with a red ✗ in the Actions tab, with
   the exact problems listed, and GitHub emails the account owner.
4. **Manual re-deploy:** Actions tab → "Validate and deploy site" → **Run workflow**.
   A manual run checks the essays but skips the essay-commit rules. If a rejected
   `Publish:` commit ever blocks deployment, revert it (section 7), then run the
   workflow manually.
5. The site is served over HTTPS through GitHub's global content delivery network (CDN).

No deploy keys, tokens or secrets are stored in this repository.

## 7. Rolling back

Every change is a "commit", and any commit can be undone safely:

```powershell
git log --oneline                 # find the commit that caused the problem
git revert <commit-id>            # creates a new commit that undoes it
git push                          # the site returns to the earlier state
```

`git revert` adds a new commit instead of erasing history. That is deliberate:
the `main` branch is protected against history rewrites (see Security).

## 8. Custom domain: jakehramos.com

The site is served at **https://jakehramos.com/** (set up 2026-12-01). Old
`jakehramos.github.io` links redirect to it automatically. Nothing in the code or
the essays depends on the domain: all links inside the site are relative.

| Where | Setting |
|---|---|
| Registrar | Porkbun (owner's account). DNS is hosted by Porkbun. |
| GitHub account → Settings → Pages → Verified domains | `jakehramos.com` **verified** (prevents anyone else attaching it to their own GitHub Pages site). Keep the TXT record below in place. |
| Repository → Settings → Pages | Custom domain `jakehramos.com`, **Enforce HTTPS** on. With the Actions-based deployment no `CNAME` file is needed in the repository. |

DNS records at Porkbun:

| Type | Host | Value | Purpose |
|---|---|---|---|
| `ALIAS` | `jakehramos.com` | `jakehramos.github.io` | The website (Porkbun answers with GitHub's four IPv4 and four IPv6 addresses) |
| `CNAME` | `www` | `jakehramos.github.io` | `www.jakehramos.com` redirects to `jakehramos.com` |
| `TXT` | `_github-pages-challenge-jakehramos` | (verification code) | GitHub domain verification. Do not delete. |
| `MX`, `TXT` (SPF) | `jakehramos.com` | Porkbun defaults | Porkbun email forwarding, unrelated to the website |

There is deliberately **no wildcard (`*`) record**: GitHub advises against them
because unused subdomains could be claimed by someone else's Pages site.

**Renewal:** the domain must be renewed yearly at Porkbun (keep auto-renew on).
If it ever lapsed, the site would still be reachable at `jakehramos.github.io`
after removing the custom domain in the repository's Pages settings.

## 9. Security

### Configured
- **Least-privilege deployment:** the workflow is read-only by default. The build
  job can read code and earlier workflow results, nothing else. Only the final
  deploy job gets the two permissions it needs (`pages: write`, `id-token: write`),
  and only through GitHub's protected `github-pages` environment.
  There are no stored secrets or deploy keys.
- **GitHub Actions locked down:** only GitHub-owned actions may run, the default
  workflow token is read-only, and workflows cannot create or approve pull requests.
- **Publishing guardrails:** essay commits (`Publish:` / `Revise:`) that touch
  anything other than essays and images are rejected before deployment.
  Raw scripts, embedded frames and externally hosted images in essays are rejected too.
- **Branch protection on `main`** (repository ruleset): blocks force-pushes
  (history rewrites) and blocks deleting the branch.
- **Secret scanning and push protection:** GitHub scans commits for
  accidentally included passwords or API keys and blocks pushes that contain them.
- **HTTPS enforced** on the live site.
- **Private commit email:** commits use GitHub's `noreply` address, not a personal email.
- **Content Security Policy** (a browser security rule set in a page tag): every page may only load
  resources (images, scripts, styles) from its own site. There's no JavaScript.
- **Drafts kept out of the public repository** (stored in OneDrive). `.gitignore`
  also blocks `drafts/` and `private/` folders as a safety net.
- **Unused features disabled** (wiki, projects) to reduce surface area.

### Limitations of the free GitHub Pages plan
- **Repository must be public.** All files and the full history are visible to anyone.
- **No custom HTTP security headers.** GitHub Pages doesn't allow setting headers
  such as `Content-Security-Policy`, `X-Frame-Options` or `Permissions-Policy`.
  A CSP `<meta>` tag partly makes up for this, but `frame-ancestors` (which
  prevents the site from being embedded in other sites) can't be set that way.
- **No server-side control:** no custom redirects, access control or rate limiting.
- **No first-party analytics or server logs** are available to the site owner.
- **Jekyll is restricted on GitHub Pages:** it runs a fixed Jekyll version (currently 3.x) in "safe mode",
  so only GitHub-approved plugins are allowed. This site uses none.
- **Usage limits:** 1 GB published site size, a soft limit of 100 GB/month bandwidth,
  and a soft limit of 10 builds/hour. That's far more than an essay site needs.
- **GitHub controls the platform:** its terms of service apply, and the hosting
  terms could change. Because the essays are plain Markdown files in Git, moving
  them to another host is straightforward.

## 10. Accounts, access and manual settings

- **GitHub account:** `jakehramos`.
- **Local sign-in:** The GitHub CLI (`gh`) was authorized through GitHub's official browser
  login. The token is stored in Windows Credential Manager, never in this repository.
  It has the CLI's default scopes (`repo`, `workflow`, `read:org`, `gist`).
  Review or revoke it at any time: GitHub → Settings → Applications →
  **Authorized OAuth Apps → GitHub CLI**.
- **Settings made on github.com** (not stored in the code): Pages source
  (**GitHub Actions**), HTTPS enforcement, branch ruleset, Actions permissions,
  secret scanning / push protection, disabled wiki and projects.
- **Publishing integration:** see section 13.

### Account security tasks (owner only)
Completed by the owner on 2026-11-30. These are account-level settings, so they
aren't visible in this repository.
- [x] **Two-factor authentication** turned on for the GitHub account:
      GitHub → Settings → Password and authentication.
- [x] **"Keep my email addresses private"** and **"Block command line pushes
      that expose my email"** turned on: GitHub → Settings → Emails.

## 11. Known limitations and open items

- **About page is a placeholder:** replace its one sentence in `about.md`.
- **Light theme only:** there's no dark mode, because the design is built around paper.
  Readers can still use their browser's or device's reader mode.
- **Font download on first visit:** the fonts (about 146 KB, plus 130 KB if the page uses
  italics) download on a reader's first visit. Text appears immediately in a
  fallback serif and switches once the font arrives.
- **Older browsers:** a few refinements (balanced title line breaks, hanging
  punctuation) only work in newer browsers. Older browsers simply skip them.
- **Preview needs a one-time setup per computer** (Ruby 3.3, about 1 GB). See `PUBLISHING.md` section 12.
- **Same-day essays:** two essays with the same date are ordered by slug.
- **Validation runs on GitHub, not before the commit.** A rejected essay is
  committed to the repository but never deployed. Fix it with a `Revise:` commit.
- **Not included (deliberately, can be added later):** RSS feed, tags, year
  archives, search, a site icon (favicon), and social-sharing previews.

## 12. Recurring costs

**$0 beyond the domain.** GitHub (free plan), GitHub Pages, GitHub Actions (free for public
repositories) and the OneDrive drafts folder (already part of your Microsoft
account) cost nothing extra. Publishing through Claude uses your existing Claude
subscription. The only recurring cost is the domain `jakehramos.com`, renewed yearly at Porkbun.

## 13. Publishing integration (connecting Claude to GitHub)

The repository side is complete: any AI agent that can **create a file and
commit to `main`** in this repository can publish by following `PUBLISHING.md`.
The connection itself lives in your Claude account, not in this repository.

| Option | Status | Notes |
|---|---|---|
| **Claude desktop app, Code tab ("Essays" sidebar group)** | **Recommended. Works today (verified 2026-11-30)** | Each essay is a session in this project folder. Private preview in the app's built-in browser, then publish on `DEPLOY`. Uses the GitHub CLI login on this PC. |
| **Claude Code in VS Code on this PC** | Works | Same tools and login as the desktop app. |
| **Claude Code on the web** (claude.ai/code) | For any computer, not yet verified | Install the Claude GitHub app and grant it **only** this repository. The cloud session installs Ruby and runs `_preview/preview.py setup`. The preview is shown as a private Claude artifact. |
| **A Claude Project named "Essays"** (claude.ai chat) | Not recommended | It cannot run Jekyll, so it cannot show a faithful preview. Claude's built-in GitHub integration for Projects reads files but cannot commit. |

Whichever option is used, grant access to **this repository only**, and keep the
publishing instructions in the Project or session pointing to `PUBLISHING.md`.
