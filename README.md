# jhudram.github.io

The source for a personal website where essays are published and archived.

- **Live site:** https://jhudram.github.io/
- **Repository:** https://github.com/JHudRam/jhudram.github.io

**Status:** Phase 1 (technical foundation) is complete. The site is a placeholder page.
Design and essay features have not been built yet.

---

## 1. Technology choices

| Concern | Choice | Why |
|---|---|---|
| Content format | Plain HTML files | Every browser can read them, now and decades from now. No build tools or packages to maintain. |
| Version control | Git, hosted on GitHub | The full history of every change, and an easy way to undo changes. The repository can be copied to any other host. |
| Hosting | GitHub Pages, deployed straight from the `main` branch | Free, HTTPS included, supports custom domains, and needs no servers or databases. |
| Build step | None | Files are published exactly as they are. Phase 2 may add one if it's needed. |
| Third-party dependencies | None | Nothing to update, and no outside code that could be compromised. |

There's no database, backend server, login system or API. The site is just static files.

## 2. Repository structure

```
.
├── index.html       The home page (currently a placeholder)
├── .nojekyll        Empty file. Tells GitHub Pages to publish files as-is
│                    (it turns off GitHub's optional "Jekyll" processing).
├── .gitignore       Files Git must never commit (secrets, drafts/, OS junk)
├── .gitattributes   Keeps line endings consistent across operating systems
└── README.md        This document
```

## 3. How hosting and deployment work

1. The `main` branch on GitHub is the **production source of truth**. Whatever is
   on `main` is what the public site shows.
2. When a change reaches `main`, GitHub Pages automatically runs its built-in
   job (`pages-build-deployment`, visible under the repository's **Actions** tab)
   and publishes the files. This usually takes under a minute.
3. The site is served over HTTPS through GitHub's global content delivery network (CDN).

No workflow files, deploy keys or tokens are stored in this repository.
GitHub handles deployment internally.

## 4. Updating the site

On this computer, the project lives at `C:\Users\Jake Ramos\Projects\jhudram.github.io`.

```powershell
cd "C:\Users\Jake Ramos\Projects\jhudram.github.io"
git pull                          # get the latest version first
# ...edit files...
git status                        # review exactly which files changed
git add <file names>              # stage only the files you intend to publish
git commit -m "Describe the change"
git push                          # publishes to the live site within ~1 minute
```

Run `git status` before every commit. **Everything you commit is public
forever**, even if you delete it later, because it stays in the history.
Keep unfinished writing in a `drafts/` folder. `.gitignore` keeps that folder out of Git.

Small edits can also be made in the browser on github.com (open a file and click the
pencil icon, then "Commit changes").

### Previewing changes locally (before publishing)

Python's built-in web server shows the site on your own computer without
publishing anything. Run this in a terminal from the project folder:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000 in a browser and refresh it after saving a file.
Press `Ctrl+C` in the terminal to stop the server. `--bind 127.0.0.1` means only
this computer can see the preview, not other devices on the network.

### Working from another computer

GitHub holds the master copy. Only work that has been **committed and pushed**
is saved there. Uncommitted edits and anything in `drafts/` stay on the computer
where they were made.

- **No setup (any browser):** on github.com, open the repository and press the
  `.` key. This opens a full editor (github.dev). Commits made there go live
  just like a push.
- **Full setup on a new computer:** install Git and the GitHub CLI, sign in with
  `gh auth login`, then:
  ```powershell
  gh repo clone JHudRam/jhudram.github.io
  ```
- **Golden rule when switching computers:** run `git pull` before you start, and
  `git push` when you finish.

## 5. Rolling back

Every change is a "commit", and any commit can be undone safely:

```powershell
git log --oneline                 # find the commit that caused the problem
git revert <commit-id>            # creates a new commit that undoes it
git push                          # the site returns to the earlier state
```

`git revert` adds a new commit instead of erasing history. That is deliberate:
the `main` branch is protected against history rewrites (see Security).

## 6. Connecting a custom domain later

Nothing needs to change in the code. When a domain has been purchased:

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

Check GitHub's official documentation for the current IP addresses before
making the change: https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site

Domains typically cost about $10–$20/year. **None has been purchased.**

## 7. Security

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
- **Content Security Policy** (a browser security rule set in a page tag): the page may only load
  resources from its own site.
- **Unused features disabled** (wiki, projects) to reduce surface area.

### Limitations of the free GitHub Pages plan
- **Repository must be public.** All files and the full history are visible to anyone.
- **No custom HTTP security headers.** GitHub Pages doesn't allow setting headers
  such as `Content-Security-Policy`, `X-Frame-Options` or `Permissions-Policy`.
  A CSP `<meta>` tag partly makes up for this, but `frame-ancestors` (which
  prevents the site from being embedded in other sites) can't be set that way.
- **No server-side control:** no custom redirects, access control or rate limiting.
- **No first-party analytics or server logs** are available to the site owner.
- **Usage limits:** 1 GB published site size, a soft limit of 100 GB/month bandwidth,
  and a soft limit of 10 builds/hour. That's far more than an essay site needs.
- **GitHub controls the platform:** its terms of service apply, and the hosting
  terms could change. Because the site is plain files in Git, moving it to another
  host takes minutes.

## 8. Accounts, access and manual settings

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

## 9. Recurring costs

**$0.** GitHub (free plan) and GitHub Pages are free for public repositories.
The only future cost would be an optional custom domain (about $10–$20/year), which
won't be bought without explicit approval.
