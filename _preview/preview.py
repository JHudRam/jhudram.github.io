#!/usr/bin/env python3
"""Private essay preview and publishing helper.

Preview tooling only: never used by the live site. Folders starting with "_"
are never published. The full procedure is in PUBLISHING.md, section 12.

Commands (run from the repository root):

  python _preview/preview.py setup
      One-time per computer, after installing Ruby 3.3: installs the pinned
      Jekyll toolset from _preview/Gemfile.lock.

  python _preview/preview.py build drafts/<YYYY-MM-DD-slug>.md [--image SRC=assets/images/YYYY/name.ext ...]
      Builds the CURRENT live site (origin/main) plus this one essay, privately,
      with the same Jekyll toolset GitHub Pages uses (_preview/Gemfile).
      Runs the site's own essay validator first. Output: drafts/_build/site

  python _preview/preview.py serve [--port 4000]
      Serves the last preview at http://127.0.0.1:<port>/ (this computer only).

  python _preview/preview.py check
      Before deploying: confirms the essay (and images) are byte-for-byte what
      was previewed and that the live site has not changed since.

  python _preview/preview.py publish --approved
      Commits exactly the previewed files to main as "Publish: <Title>" and pushes.
      Only after the owner has explicitly approved (typed DEPLOY).

  python _preview/preview.py verify
      Checks the live essay page and the homepage after deployment.

Drafts and build output live in drafts/, which .gitignore keeps out of Git.
Uses only the Python standard library (plus Ruby/Bundler for the build).
"""

import argparse
import hashlib

import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREVIEW_DIR = ROOT / "_preview"
DRAFTS = ROOT / "drafts"
BUILD = DRAFTS / "_build"
SRC = BUILD / "src"
SITE = BUILD / "site"
MANIFEST = BUILD / "manifest.json"
REPO = "jakehramos/jakehramos.github.io"
# Override only when testing this script against a local copy of the site.
LIVE = os.environ.get("PREVIEW_LIVE_URL", "https://jakehramos.github.io")
FILENAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, **kw):
    return subprocess.run(cmd, cwd=kw.pop("cwd", ROOT), check=True, **kw)


def git(*args, capture=True):
    r = run(["git", *args], capture_output=capture, text=True)
    return r.stdout.strip() if capture else None


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_title(path):
    text = Path(path).read_text(encoding="utf-8")
    m = re.search(r'^title: "((?:[^"\\]|\\.)*)"$', text, re.M)
    if not m:
        fail(f"{path}: no title line in the front matter")
    return m.group(1).replace('\\"', '"').replace("\\\\", "\\")


def ruby_env():
    """Environment for running the pinned Jekyll toolset."""
    env = dict(os.environ)
    env["BUNDLE_GEMFILE"] = str(PREVIEW_DIR / "Gemfile")
    env["JEKYLL_ENV"] = "production"
    env["PAGES_REPO_NWO"] = REPO
    if os.name == "nt":
        rb = Path("C:/Ruby33-x64/bin")
        if rb.is_dir():
            env["PATH"] = f"{rb}{os.pathsep}{env['PATH']}"
        # Load ipv4_first.rb (see that file). RUBYOPT cannot contain spaces,
        # so use the folder's short (8.3) Windows name.
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(1024)
            ctypes.windll.kernel32.GetShortPathNameW(str(PREVIEW_DIR), buf, 1024)
            short = buf.value.replace("\\", "/")
            if short and " " not in short:
                env["RUBYOPT"] = f"-I{short} -ripv4_first"
        except Exception:
            pass
    return env


def live_base():
    git("fetch", "--quiet", "origin", "main")
    return git("rev-parse", "origin/main")


def export_tree(sha, dest):
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    data = run(["git", "archive", "--format=tar", sha], capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")


def parse_images(specs):
    images = []
    for spec in specs or []:
        if "=" not in spec:
            fail(f"--image must be SRC=assets/images/YYYY/name.ext, got {spec!r}")
        src, dest = spec.split("=", 1)
        src, dest = Path(src), dest.replace("\\", "/").lstrip("/")
        if not src.is_file():
            fail(f"image not found: {src}")
        if not re.fullmatch(r"assets/images/\d{4}/[a-z0-9][a-z0-9._-]*\.(jpe?g|png|webp|gif|svg)", dest):
            fail(f"image destination must be assets/images/YYYY/lowercase-name.ext, got {dest}")
        images.append((src, dest))
    return images


def cmd_build(args):
    essay = Path(args.essay).resolve()
    if not essay.is_file():
        fail(f"essay file not found: {essay}")
    m = FILENAME_RE.match(essay.name)
    if not m:
        fail(f"file name must be YYYY-MM-DD-slug.md, got {essay.name}")
    slug = m.group(4)
    images = parse_images(args.image)

    base = live_base()
    print(f"Live site source (origin/main): {base}")
    export_tree(base, SRC)

    posts = SRC / "_posts"
    clash = [p.name for p in posts.glob(f"*-{slug}.md") if FILENAME_RE.match(p.name) and FILENAME_RE.match(p.name).group(4) == slug]
    if clash:
        fail(f"slug '{slug}' is already used by {clash[0]}. Choose {slug}-2 (see PUBLISHING.md section 5).")
    for src, dest in images:
        if (SRC / dest).exists():
            fail(f"{dest} already exists on the live site; choose another image name")

    shutil.copyfile(essay, posts / essay.name)
    for src, dest in images:
        (SRC / dest).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, SRC / dest)

    print("Validating with the site's own validator...")
    v = subprocess.run([sys.executable, str(SRC / ".github/scripts/validate_essays.py")], cwd=SRC)
    if v.returncode:
        fail("validation failed (see above). Nothing was built.")

    # No need to empty SITE first: Jekyll removes stale files from its destination
    # itself (and on Windows a running preview server keeps the folder locked).
    print("Building with Jekyll (same versions as GitHub Pages)...")
    env = ruby_env()
    ruby = find_ruby(env)
    b = subprocess.run([ruby, "-S", "bundle", "exec", "jekyll", "build", "--source", str(SRC), "--destination", str(SITE)],
                       cwd=SRC, env=env)
    if b.returncode:
        fail("Jekyll build failed (see above).")
    page = SITE / "essays" / slug / "index.html"
    if not page.is_file():
        fail(f"build finished but {page} was not produced")

    manifest = {
        "base_sha": base,
        "essay_file": essay.name,
        "essay_source": str(essay),
        "essay_sha256": sha256(essay),
        "title": read_title(essay),
        "slug": slug,
        "url": f"{LIVE}/essays/{slug}/",
        "images": [{"source": str(Path(s).resolve()), "dest": d, "sha256": sha256(s)} for s, d in images],
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nPREVIEW READY (not published)\n  Essay page: /essays/{slug}/\n  Homepage:   /\n  Future URL: {manifest['url']}")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_error(self, code, message=None, explain=None):
        page = SITE / "404.html"
        if code == 404 and page.is_file():
            body = page.read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().send_error(code, message, explain)


def find_ruby(env):
    ruby = shutil.which("ruby", path=env["PATH"])
    if not ruby:
        fail("Ruby is not installed. See PUBLISHING.md section 12 (one-time setup).")
    return ruby


def cmd_setup(args):
    env = ruby_env()
    ruby = find_ruby(env)
    run([ruby, "-S", "gem", "install", "bundler", "--conservative", "--no-document"], env=env)
    run([ruby, "-S", "bundle", "install"], cwd=PREVIEW_DIR, env=env)
    out = run([ruby, "-S", "bundle", "exec", "ruby", "-e",
               'require "jekyll"; require "kramdown"; puts "Jekyll #{Jekyll::VERSION}, kramdown #{Kramdown::VERSION}"'],
              cwd=PREVIEW_DIR, env=env, capture_output=True, text=True).stdout.strip()
    print(f"Preview toolset ready: {out}")


def cmd_serve(args):
    if not SITE.is_dir():
        fail("no preview built yet; run the build command first")
    handler = lambda *a, **kw: QuietHandler(*a, directory=str(SITE), **kw)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"Serving private preview at http://127.0.0.1:{args.port}/ (Ctrl+C to stop)", flush=True)
    srv.serve_forever()


def load_manifest():
    if not MANIFEST.is_file():
        fail("no preview manifest; build a preview first")
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def cmd_check(args, quiet=False):
    m = load_manifest()
    problems = []
    if not Path(m["essay_source"]).is_file() or sha256(m["essay_source"]) != m["essay_sha256"]:
        problems.append("the essay file changed after the preview was built")
    for img in m["images"]:
        if not Path(img["source"]).is_file() or sha256(img["source"]) != img["sha256"]:
            problems.append(f"image {img['dest']} changed after the preview was built")
    base = live_base()
    if base != m["base_sha"]:
        changed = git("diff", "--name-only", m["base_sha"], base).splitlines()
        problems.append("the live site changed since the preview (" + ", ".join(changed[:8]) + "); rebuild the preview")
    tree = git("ls-tree", "-r", "--name-only", base, "_posts/").splitlines()
    if any(Path(p).name.endswith(f"-{m['slug']}.md") for p in tree):
        problems.append(f"slug '{m['slug']}' is already published")
    if problems:
        fail("NOT safe to deploy:\n  - " + "\n  - ".join(problems))
    if not quiet:
        print(f"OK: '{m['title']}' matches the approved preview; live site unchanged since {base[:7]}.")
    return m


def cmd_publish(args):
    if not args.approved:
        fail("refusing to publish without --approved (the owner must type DEPLOY first)")
    m = cmd_check(args, quiet=True)
    if git("status", "--porcelain", "--untracked-files=no"):
        fail("the local repository has uncommitted changes to tracked files; resolve them first")
    try:
        email = git("config", "user.email")
    except subprocess.CalledProcessError:
        email = ""
    if not email.endswith("@users.noreply.github.com"):
        fail("commit identity must be the owner's GitHub noreply address (README section 9). "
             "Set it in this repository: git config user.name jakehramos && "
             "git config user.email 97527427+jakehramos@users.noreply.github.com")
    git("switch", "--quiet", "main", capture=False)
    git("merge", "--quiet", "--ff-only", "origin/main", capture=False)
    if git("rev-parse", "HEAD") != m["base_sha"]:
        fail("local main does not match the previewed live site; rebuild the preview")
    targets = [f"_posts/{m['essay_file']}"]
    shutil.copyfile(m["essay_source"], ROOT / targets[0])
    for img in m["images"]:
        (ROOT / img["dest"]).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(img["source"], ROOT / img["dest"])
        targets.append(img["dest"])
    git("add", "--", *targets, capture=False)
    staged = git("diff", "--cached", "--name-status").splitlines()
    if sorted(staged) != sorted(f"A\t{t}" for t in targets):
        git("reset", "--quiet", "--", *targets, capture=False)
        fail(f"unexpected staged changes {staged}; nothing committed")
    try:
        git("commit", "--quiet", "-m", f"Publish: {m['title']}", capture=False)
    except subprocess.CalledProcessError:
        git("reset", "--quiet", "--", *targets, capture=False)
        for t in targets:
            (ROOT / t).unlink(missing_ok=True)
        fail("commit failed; nothing was committed or pushed, and the working copy was restored")
    sha = git("rev-parse", "HEAD")
    try:
        git("push", "--quiet", "origin", "main", capture=False)
    except subprocess.CalledProcessError:
        fail(f"commit {sha[:7]} was made locally but the push FAILED. Do not re-commit. "
             "Fix the connection, then run: git push origin main")
    m["commit"] = sha
    MANIFEST.write_text(json.dumps(m, indent=2), encoding="utf-8")
    print(f"Committed and pushed {sha[:7]}: Publish: {m['title']}\n  https://github.com/{REPO}/commit/{sha}")


def fetch(url):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "essay-preview-verify"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


def cmd_verify(args):
    m = load_manifest()
    m["url"] = f"{LIVE}/essays/{m['slug']}/"
    deadline = time.time() + args.timeout
    want_page = (SITE / "essays" / m["slug"] / "index.html").read_text(encoding="utf-8")
    prose = lambda s: re.sub(r"\s+", " ", (re.search(r'<div class="prose">(.*?)</div>\s*</article>', s, re.S) or [None, ""])[1]).strip()
    last = ""
    while time.time() < deadline:
        try:
            st, page = fetch(f"{m['url']}?v={int(time.time())}")
            _, home = fetch(f"{LIVE}/?v={int(time.time())}")
            if st == 200 and f'href="/essays/{m["slug"]}/"' in home:
                same = prose(page) == prose(want_page)
                print(f"LIVE: {m['url']}\n  Homepage lists it: yes\n  Essay text identical to approved preview: {'yes' if same else 'NO'}")
                sys.exit(0 if same else 2)
            last = f"page status {st}, homepage listing {'yes' if m['slug'] in home else 'not yet'}"
        except Exception as e:
            last = str(e)
        time.sleep(15)
    fail(f"not live after {args.timeout}s ({last}). Check https://github.com/{REPO}/actions")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup")
    b = sub.add_parser("build"); b.add_argument("essay"); b.add_argument("--image", action="append")
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, default=4000)
    sub.add_parser("check")
    pub = sub.add_parser("publish"); pub.add_argument("--approved", action="store_true")
    v = sub.add_parser("verify"); v.add_argument("--timeout", type=int, default=600)
    args = p.parse_args()
    {"setup": cmd_setup, "build": cmd_build, "serve": cmd_serve, "check": cmd_check, "publish": cmd_publish, "verify": cmd_verify}[args.cmd](args)


if __name__ == "__main__":
    main()
