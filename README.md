# jhudram.github.io

The source for a personal website where essays are published and archived.

- **Live site:** https://jhudram.github.io/
- **Repository:** https://github.com/JHudRam/jhudram.github.io

**Status:**
- Phase 1 (technical foundation) is complete.
- Phase 2 (architecture and content management) is complete. The site is a working,
  unstyled skeleton with no essays published yet.
- Visual design is Phase 3.

---

## 1. Technology choices

| Concern | Choice | Why |
|---|---|---|
| Essays | One Markdown (`.md`) file per essay | Plain text that's readable without any software, now and decades from now. |
| Site generator | Jekyll, run by GitHub Pages itself | Built into GitHub Pages. Nothing to install or maintain, and no build scripts. |
| Templates | Two small HTML files in `_layouts/` | Kept separate from the writing, so the design can change without touching essays. |
| Version control | Git, hosted on GitHub | The full history of every change and an easy way to undo changes. Portable to any host. |
| Hosting | GitHub Pages, deployed from the `main` branch | Free, HTTPS included, supports custom domains, and needs no servers or databases. |
| Drafts | A private OneDrive folder, outside the repository | Unpublished writing never enters the public repository. |
| Third-party dependencies | None added | Jekyll and its Markdown converter are provided and updated by GitHub. |

There's no database, backend server, login system, API or JavaScript.

**Why Jekyll:** it's the only site generator GitHub Pages runs natively, so publishing
needs no build pipeline of our own. If the site ever moves elsewhere, the Markdown
essays move with it unchanged. Most other site generators can read this format.

## 2. Repository structure

```
.
├── _posts/                  THE ESSAYS. One Markdown file per published essay.
│   └── 2027-01-15-on-memory.md   (example name: date + slug)
├── _layouts/                Page templates (structure only, no styling yet)
│   ├── default.html         Shared frame for every page (head, site link home)
│   └── essay.html           Essay page: title, date, content, navigation
├── assets/images/           Images used in essays
├── index.html               Homepage: the automatic list of all essays
├── _config.yml              Site settings (title, URL format, Markdown options)
├── .gitignore               Files Git must never commit
├── .gitattributes           Keeps line endings consistent across operating systems
└── README.md                This document (not published on the website)
```

Folders starting with `_` are Jekyll's working folders and are never published
directly. `.gitkeep` files are empty placeholders that keep empty folders in Git.

## 3. How the website works

### Homepage (`/`)
Lists every essay in `_posts/`, newest first, as *date: title*. Each title links
to the essay. The list is generated automatically on every publish, so it's
never edited by hand.

### Essay pages (`/essays/<slug>/`)
Each essay file automatically becomes a page showing the title, publication
date, full content, links to the next newer and older essays, and a link back
to the homepage. The site name at the top of every page also links home.

### Permanent addresses
An essay's address is taken from its **file name**, not its title:

```
_posts/2027-01-15-on-memory.md   →   https://jhudram.github.io/essays/on-memory/
```

- Editing the **title** or **content** never changes the address (title change verified in testing).
- Changing the **date** in the file name never changes the address either.
- **Never rename the slug part** of a published essay's file name, or delete a
  published essay, unless you accept that existing links to it will break.
- Each slug must be unique across the whole archive.
- Addresses don't include the domain, so they carry over unchanged to a custom domain.

## 4. Publishing workflow

### Writing drafts (private)
Drafts live in **`C:\Users\Jake Ramos\OneDrive\Documents\Essay Drafts`**. That folder is
private, synced by OneDrive to your other computers, and is not part of the
website. It contains `_TEMPLATE.md` to copy for each new essay.

### Essay file format
```markdown
---
title: "The Essay Title"
---

The essay text, in Markdown.
```

- **File name:** `YYYY-MM-DD-slug.md`
  - The date is the publication date shown on the site. Essays are ordered by this date.
  - The slug is lowercase letters, numbers and hyphens, and becomes the address.
- **`title`** (required): the displayed title. Keep the quotation marks.
- Nothing else is needed. The page template is applied automatically.

### Publishing an essay
1. Copy the finished draft into `_posts/` and name it `YYYY-MM-DD-slug.md`.
2. Publish it:
   ```powershell
   cd "C:\Users\Jake Ramos\Projects\jhudram.github.io"
   git pull
   git add _posts/2027-01-15-on-memory.md
   git commit -m "Publish: On Memory"
   git push
   ```
3. Within about a minute, the essay is live at its address and listed on the homepage.

Updating an essay works the same way: edit the file in `_posts/`, then commit and push.

**There's no private preview.** We chose not to install Jekyll locally, to keep
this PC free of extra software, so publishing is the preview. Read the live page
after each push, and fix it with another push if needed.

### Supported formatting (Markdown)

| You write | You get |
|---|---|
| `## Heading` / `### Subheading` | Section headings (the essay title is already the top-level heading) |
| `*italic*`, `**bold**` | *italic*, **bold** |
| `[text](https://example.com)` | A hyperlink |
| `> quoted text` | A block quotation |
| `A claim.[^1]` and later `[^1]: The note.` | A numbered footnote, collected at the end |
| `![description](/assets/images/2027/photo.jpg)` | An image (store the file in `assets/images/`) |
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
  `gh auth login`, then run `gh repo clone JHudRam/jhudram.github.io`.
- **Golden rule:** run `git pull` before you start, and `git push` when you finish.

**Everything committed is public forever**, even if deleted later, because it stays
in the history. Run `git status` before every commit.

## 5. How hosting and deployment work

1. The `main` branch on GitHub is the **production source of truth**.
2. On every push, GitHub Pages runs its built-in job (`pages-build-deployment`,
   visible under the repository's **Actions** tab). It builds the site with
   Jekyll and publishes it, usually in under a minute.
3. If a build fails (for example, broken front matter at the top of an essay), the
   **previous version stays live**, and the failure shows with a red ✗ in the Actions tab.
   GitHub also emails the account owner.
4. The site is served over HTTPS through GitHub's global content delivery network (CDN).

No workflow files, deploy keys or tokens are stored in this repository.

## 6. Rolling back

Every change is a "commit", and any commit can be undone safely:

```powershell
git log --oneline                 # find the commit that caused the problem
git revert <commit-id>            # creates a new commit that undoes it
git push                          # the site returns to the earlier state
```

`git revert` adds a new commit instead of erasing history. That is deliberate:
the `main` branch is protected against history rewrites (see Security).

## 7. Connecting a custom domain later

Nothing needs to change in the code or the essays. When a domain has been purchased:

1. **Verify the domain with GitHub first** (prevents domain takeover):
   GitHub → profile picture → **Settings → Pages → Add a domain**, then add the
   TXT record it shows at your domain registrar.
2. At the registrar, add DNS records:
   - Apex domain (`example.com`): four `A` records pointing to
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
     (and optionally `AAAA` records `2606:50c0:8000::153`, `2606:50c0:8001::153`,
     `2606:50c0:8002::153`, `2606:50c0:8003::153`).
   - `www` subdomain: a `CNAME` record pointing to `jhudram.github.io`.
3. In this repository: **Settings → Pages → Custom domain**, enter the domain, save.
   GitHub will add a `CNAME` file to the repository automatically.
4. Once the certificate is issued (minutes to a day), make sure **Enforce HTTPS**
   is checked.

Old `jhudram.github.io` links will then redirect automatically to the new domain.
Check GitHub's official documentation for the current IP addresses before
making the change: https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site

Domains typically cost about $10–$20/year. **None has been purchased.**

## 8. Security

### Configured
- **Least-privilege deployment:** GitHub's built-in Pages job does the deploying.
  There are no custom workflows, stored secrets or deploy keys.
- **GitHub Actions locked down:** only GitHub-owned actions may run, the default
  workflow token is read-only, and workflows cannot create or approve pull requests.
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

## 9. Accounts, access and manual settings

- **GitHub account:** `JHudRam`.
- **Local sign-in:** The GitHub CLI (`gh`) was authorized through GitHub's official browser
  login. The token is stored in Windows Credential Manager, never in this repository.
  It has the CLI's default scopes (`repo`, `workflow`, `read:org`, `gist`).
  Review or revoke it at any time: GitHub → Settings → Applications →
  **Authorized OAuth Apps → GitHub CLI**.
- **Settings made on github.com** (not stored in the code): Pages source
  (`main` / root), HTTPS enforcement, branch ruleset, Actions permissions,
  secret scanning / push protection, disabled wiki and projects.

### Account security tasks (owner only)
Completed by the owner on 2026-11-30. These are account-level settings, so they
aren't visible in this repository.
- [x] **Two-factor authentication** turned on for the GitHub account:
      GitHub → Settings → Password and authentication.
- [x] **"Keep my email addresses private"** and **"Block command line pushes
      that expose my email"** turned on: GitHub → Settings → Emails.

## 10. Known limitations and open items

- **Placeholder text:** the site title ("Essays") and the homepage heading are
  placeholders until Phase 3 (design and branding).
- **No styling:** pages are plain, unstyled HTML on purpose. Phase 3 will add the look.
- **No local preview:** publishing is the preview (see section 4).
- **Same-day essays:** two essays with the same date are ordered by file name.
  To control their order, add a time to the front matter,
  for example `date: 2027-01-15 18:00:00`.
- **Not included (deliberately, can be added later):** RSS feed, tags, year
  archives, an About page, a custom 404 page, search, and social-sharing previews.

## 11. Recurring costs

**$0.** GitHub (free plan), GitHub Pages and the OneDrive drafts folder (already
part of your Microsoft account) cost nothing extra. The only future cost would be an
optional custom domain (about $10–$20/year), which won't be bought without explicit approval.
