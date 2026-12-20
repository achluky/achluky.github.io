#!/usr/bin/env python3
"""
Evaluasi proyek kelompok di GitHub berdasarkan roster (RB.csv).

Kriteria:
 1) Jumlah commit per kontributor
 2) Keseriusan proyek (intensitas & pola commit)
 3) Kesesuaian pesan commit dengan file yang diubah/ditambah
 4) Faktor kontribusi per anggota (riwayat commit/PR + lembar kontribusi)

Roster (CSV/TSV tanpa header):  kelompok, nim, nama, login_github, judul, url_repo

Pemakaian:
  python3 evaluate_repo.py RA.csv RB.csv RC.csv [--deadline 2026-12-14] [--only "RB:Kelompok 1"]

Hasil:
  output/<kelas>/<owner>__<repo>/...  rincian lokal (CSV, PNG, ringkasan.md) – tidak dipublikasikan
  output/<kelas>/ringkasan_kelas.md   ringkasan per kelas
  data/summary.json          data untuk halaman index.html (dipublikasikan)

Token GitHub diambil dari env GITHUB_TOKEN atau git credential helper (osxkeychain).
"""
import argparse, json, math, os, re, subprocess, unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
EXCLUDE = {"achluky"}                                  # dosen / non-anggota
BOT = re.compile(r"\[bot\]|dependabot|github-actions|noreply@github\.com$", re.I)

# ============================================================================
# Akses data
# ============================================================================
def get_token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    out = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True,
                         env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}).stdout
    return dict(l.split("=", 1) for l in out.splitlines() if "=" in l).get("password")


class GH:
    def __init__(self, owner, repo, token):
        self.url = f"https://api.github.com/repos/{owner}/{repo}"
        self.s = requests.Session()
        self.s.headers.update({"Accept": "application/vnd.github+json"})
        if token:
            self.s.headers["Authorization"] = f"token {token}"

    def get(self, path=""):
        r = self.s.get(self.url + path)
        r.raise_for_status()
        return r.json()

    def get_all(self, path, **params):
        params.setdefault("per_page", 100)
        url, items = self.url + path, []
        while url:
            r = self.s.get(url, params=params)
            if r.status_code in (404, 409):           # 409 = repo kosong
                return []
            r.raise_for_status()
            data = r.json()
            if isinstance(data, dict):
                key = [k for k, v in data.items() if isinstance(v, list)]
                data = data[key[0]] if key else []
            items += data
            url, params = r.links.get("next", {}).get("url"), {}
        return items


def git(repo_dir, *args):
    return subprocess.run(["git", "-C", str(repo_dir), *args],
                          capture_output=True, text=True, check=True).stdout


def clone_or_update(url, repo_dir):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    if repo_dir.exists():
        subprocess.run(["git", "-C", str(repo_dir), "remote", "update", "--prune"],
                       check=True, env=env, capture_output=True, text=True)
    else:
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--mirror", "-q", url, str(repo_dir)],
                       check=True, env=env, capture_output=True, text=True)


# ============================================================================
# Ekstraksi commit (semua branch, commit unik)
# ============================================================================
SEP = "\x1e"
def load_commits(repo_dir):
    fmt = SEP + "%H%x1f%P%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%b%x1f"
    raw = git(repo_dir, "log", "--all", "--numstat", "--no-renames", f"--format={fmt}")
    rows = []
    for chunk in raw.split(SEP)[1:]:
        head, _, numstat = chunk.rpartition("\x1f")
        sha, parents, an, ae, adate, subj, body = head.split("\x1f")[:7]
        files = []
        for line in numstat.strip().splitlines():
            p = line.split("\t")
            if len(p) == 3:
                files.append((p[2], int(p[0]) if p[0].isdigit() else 0, int(p[1]) if p[1].isdigit() else 0))
        rows.append(dict(sha=sha, parents=parents.split(), author_name=an, author_email=ae.lower(),
                         date=pd.Timestamp(adate), subject=subj.strip(), body=body.strip(),
                         files=files, is_merge=len(parents.split()) > 1))
    st = {}
    for chunk in git(repo_dir, "log", "--all", "--name-status", "--no-renames",
                     f"--format={SEP}%H").split(SEP)[1:]:
        lines = chunk.strip().splitlines()
        if lines:
            st[lines[0]] = {l.split("\t")[-1]: l[0] for l in lines[1:] if "\t" in l}
    for r in rows:
        r["status"] = st.get(r["sha"], {})
    return rows


def branches_containing(repo_dir):
    res = defaultdict(list)
    for b in git(repo_dir, "for-each-ref", "--format=%(refname:short)", "refs/heads").split():
        for sha in git(repo_dir, "rev-list", b).split():
            res[sha].append(b)
    return res


# ============================================================================
# Identitas: petakan identitas git ke anggota roster
# ============================================================================
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def match_member(cands, roster):
    """cands: list string (nama/email-local/login). roster: list dict(login,nama).
    Kembalikan login roster terbaik bila cukup mirip."""
    best, best_s = None, 0.0
    for m in roster:
        keys = [norm(m["login"]), norm(m["nama"])] + [norm(t) for t in m["nama"].split() if len(t) > 3]
        for c in cands:
            c = norm(c)
            if not c or len(c) < 3:
                continue
            for k in keys:
                if not k:
                    continue
                s = SequenceMatcher(None, c, k).ratio()
                if len(c) >= 5 and len(k) >= 5 and (c in k or k in c):
                    s = max(s, 0.9)
                if s > best_s:
                    best, best_s = m["key"], s
    return best if best_s >= 0.75 else None


def resolve_identities(commits, api_commits, roster):
    lc = {m["login"].lower(): m["key"] for m in roster if m["login"]}
    sha2login = {c["sha"]: (c.get("author") or {}).get("login") for c in api_commits}
    email2member = {}
    # pass 1: login GitHub hasil API
    for c in commits:
        lg = sha2login.get(c["sha"])
        c["gh_login"] = lg
        c["member"] = lc.get(lg.lower()) if lg else None
        if c["member"]:
            email2member.setdefault(c["author_email"], c["member"])
    # pass 2: email yang sama / kemiripan nama
    for c in commits:
        if c["member"]:
            continue
        ident = c["gh_login"] or c["author_name"]
        if ident.lower() in EXCLUDE:
            c["member"] = "__exclude__"
        elif BOT.search(c["author_name"]) or BOT.search(c["author_email"]) or (c["gh_login"] and "[bot]" in c["gh_login"]):
            c["member"] = "__bot__"
        else:
            c["member"] = (email2member.get(c["author_email"])
                           or match_member([c["gh_login"] or "", c["author_name"],
                                            c["author_email"].split("@")[0]], roster)
                           or f"?{ident}")
    return commits


# ============================================================================
# Kesesuaian pesan commit vs file
# ============================================================================
FILE_RULES = [
    ("tests",      r"(^|/)tests?/|(^|/)test_[^/]*\.py$|_test\.py$|conftest\.py$"),
    ("ci",         r"^\.github/|ruff\.toml|\.pre-commit|pyproject\.toml|setup\.cfg|Makefile"),
    ("deploy",     r"(^|/)Dockerfile|docker-compose|\.dockerignore|compose\.ya?ml"),
    ("api",        r"^api/|(^|/)app/|main\.py$|schemas?\.py$|streamlit|gradio"),
    ("monitoring", r"monitor|drift|evidently"),
    ("features",   r"src/features/|prepar|preprocess|feature"),
    ("data",       r"^data/|\.dvc$|^\.dvc/|dvc\.ya?ml|dvc\.lock|\.dvcignore|src/data/|valid|\.csv$"),
    ("training",   r"src/models/|train|tune|optuna|mlflow|mlruns|register|models?/|params\.ya?ml|\.pkl$|\.joblib$|evaluat"),
    ("notebook",   r"\.ipynb$"),
    ("config",     r"params\.ya?ml|requirements.*\.txt|\.gitignore|\.env|config"),
    ("docs",       r"\.md$|\.rst$|^docs/|README|\.pdf$|\.docx?$|^reports/|\.png$|\.jpe?g$"),
]
MSG_RULES = [
    ("tests",      r"\btest\w*|pengujian|\buji\b|pytest|unit ?test"),
    ("ci",         r"\bci\b|\bcd\b|ci/cd|workflow|github actions|\bactions?\b|\blint|ruff|pre-commit"),
    ("deploy",     r"docker|compose|deploy\w*|container|kontainer"),
    ("api",        r"\bapi\b|endpoint|fastapi|schema|health|predict|prediksi|serving|streamlit|gradio|\bapp\b|aplikasi"),
    ("monitoring", r"monitor\w*|drift|evidently|\bpsi\b|retrain\w*"),
    ("features",   r"preprocess\w*|prepar\w*|feature|fitur|praproses"),
    ("data",       r"\bdata\b|dataset|\bdvc\b|validasi|validat\w*|split|pembagian|\braw\b|\bcsv\b"),
    ("training",   r"train\w*|latih|\bmodel\w*|mlflow|optuna|tuning|hyperparam\w*|regist\w*|champion|kandidat|metri[ck]|evaluasi|evaluat\w*"),
    ("notebook",   r"notebook|ipynb|eksplorasi|\beda\b"),
    ("config",     r"params|konfigurasi|config\w*|requirement|dependen\w*|gitignore|setup"),
    ("docs",       r"\bdocs?\b|documentation|dokumentasi|readme|model[ _-]?card|laporan|report|deskripsi|proposal|gambar|image"),
]
CONV = {"feat", "fix", "docs", "test", "tests", "ci", "chore", "refactor", "build", "style", "perf"}
CONV_TYPE_CAT = {"docs": {"docs"}, "test": {"tests"}, "tests": {"tests"}, "ci": {"ci"}, "build": {"deploy", "config"}}
GENERIC = re.compile(r"^(update|upload|add files via upload|fix|first commit|initial commit|commit|changes?|"
                     r"wip|test|edit|revisi|perbaikan|tambah file|update \S+|create \S+|delete \S+|add \S+)$", re.I)
STOP = {"dan", "yang", "untuk", "dengan", "add", "the", "and", "for", "menambahkan", "tambahkan", "tambah",
        "update", "fix", "feat", "file", "files", "ke", "di", "pada", "via", "upload", "create", "delete"}


def file_cats(path):
    return {c for c, rx in FILE_RULES if re.search(rx, path, re.I)} or {"other"}


def msg_cats(msg):
    m = msg.lower()
    cats = {c for c, rx in MSG_RULES if re.search(rx, m)}
    t = re.match(r"^(\w+)(\(([^)]*)\))?!?:", m)
    if t and t.group(1) in CONV:
        cats |= CONV_TYPE_CAT.get(t.group(1), set())
        if t.group(3):
            cats |= {c for c, rx in MSG_RULES if re.search(rx, t.group(3))}
    return cats


def consistency(c):
    if c["is_merge"]:
        return dict(msg_cats="", file_cats="", precision=None, recall=None, score=None, label="Merge")
    msg = c["subject"] + " " + c["body"]
    files = [f for f, _, _ in c["files"]]
    mc = msg_cats(msg)
    if not files:
        return dict(msg_cats=",".join(sorted(mc)), file_cats="", precision=None, recall=None,
                    score=None, label="Commit kosong")
    tokens = {w for w in re.findall(r"[a-z][a-z0-9_]{2,}", msg.lower()) if w not in STOP}
    fc_all, explained = set(), 0
    for f in files:
        fc = file_cats(f)
        fc_all |= fc
        if (fc & mc) or any(tok in f.lower() for tok in tokens):
            explained += 1
    precision = explained / len(files)
    recall = (len(mc & fc_all) / len(mc)) if mc else 0.0
    generic = bool(GENERIC.match(c["subject"].strip())) or len(c["subject"].split()) < 2
    if generic and not mc:
        score, label = 0.0, "Pesan generik"
    else:
        score = round(0.6 * precision + 0.4 * recall, 3)
        label = "Sesuai" if score >= 0.7 else "Sebagian sesuai" if score >= 0.4 else "Tidak sesuai"
    return dict(msg_cats=",".join(sorted(mc)), file_cats=",".join(sorted(fc_all)),
                precision=round(precision, 3), recall=round(recall, 3), score=score, label=label)


# ============================================================================
# Helper
# ============================================================================
NOISE = re.compile(r"\.(csv|lock|json|pkl|joblib|png|jpe?g|gif|parquet|zip|pdf|h5|pt|onnx|svg|html|ipynb)$|"
                   r"dvc\.lock|package-lock|poetry\.lock|^mlruns/|^mlartifacts/|\.ipynb_checkpoints", re.I)

def effective_churn(files):
    raw = sum(a + d for f, a, d in files if not NOISE.search(f))
    return raw, math.log1p(raw)


def share(s):
    s = pd.Series(s).fillna(0).astype(float)
    return s / s.sum() if s.sum() > 0 else s * 0


def gini(x):
    x = pd.Series(x).astype(float).values
    if len(x) == 0 or x.mean() == 0:
        return 1.0
    return float(abs(x[:, None] - x[None, :]).sum() / (2 * len(x) ** 2 * x.mean()))


def nn(v, nd=3):
    """nilai aman untuk JSON."""
    if v is None:
        return None
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return None if math.isnan(v) else round(v, nd)
    return v


GENERIC_TASK = re.compile(r"^((kerja|work|dev|develop|wip|tugas|branch|patch|temp|tmp|update|baru|new|tim|team|kelompok|group|main|master)?[-_ /]?\d*[-_ /]?)+$", re.I)

W = {"commit": .20, "churn": .20, "file": .15, "pr": .20, "kolaborasi": .10, "lembar": .15}


# ============================================================================
# Evaluasi satu kelompok
# ============================================================================
def evaluate_group(kelas, group, roster, repo_url, judul, token, deadline_arg):
    m = re.search(r"github\.com[/:]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", repo_url.strip())
    if not m:
        print(f"\n=== {group}: URL repo tidak valid: {repo_url!r}")
        return dict(kelompok=group, judul=judul, repo=repo_url, url=None, status="error",
                    error=f"URL repo tidak valid di roster: \"{repo_url}\"",
                    members=[dict(nama=r["nama"], nim=r["nim"], login=r["login"], key=r["key"]) for r in roster])
    owner, repo = m.groups()
    slugdir = f"{owner}__{repo}"
    out = BASE / "output" / kelas / slugdir
    out.mkdir(parents=True, exist_ok=True)
    res = dict(kelompok=group, judul=judul, repo=f"{owner}/{repo}", url=f"https://github.com/{owner}/{repo}",
               status="ok", error=None,
               members=[dict(nama=r["nama"], nim=r["nim"], login=r["login"], key=r["key"]) for r in roster])
    print(f"\n=== {group}: {owner}/{repo}")

    gh = GH(owner, repo, token)
    try:
        meta = gh.get()
    except requests.HTTPError as e:
        res.update(status="error", error=f"Repo tidak dapat diakses ({e.response.status_code}); "
                                          "pastikan akun achluky sudah diundang.")
        print("   !", res["error"]); return res
    try:
        clone_or_update(f"https://github.com/{owner}/{repo}", BASE / "repos" / f"{slugdir}.git")
    except subprocess.CalledProcessError as e:
        res.update(status="error", error=f"Gagal clone: {(e.stderr or '')[:200]}")
        print("   !", res["error"]); return res
    repo_dir = BASE / "repos" / f"{slugdir}.git"
    default_branch = meta.get("default_branch", "main")

    branches = [b["name"] for b in gh.get_all("/branches")]
    api_commits = {}
    for b in branches:
        for c in gh.get_all("/commits", sha=b):
            api_commits[c["sha"]] = c
    pr_rows, pr_shas = [], set()
    for p in gh.get_all("/pulls", state="all"):
        reviews = gh.get_all(f"/pulls/{p['number']}/reviews")
        d = gh.get(f"/pulls/{p['number']}")
        if p.get("merged_at"):
            pr_shas |= {c["sha"] for c in gh.get_all(f"/pulls/{p['number']}/commits")}
        pr_rows.append(dict(number=p["number"], author=p["user"]["login"], title=p["title"],
                            head=p["head"]["ref"], base=p["base"]["ref"], created=p["created_at"],
                            merged=p["merged_at"], merged_by=(d.get("merged_by") or {}).get("login"),
                            reviews=len(reviews),
                            reviewers=",".join(sorted({r["user"]["login"] for r in reviews
                                                       if r.get("user") and r["user"]["login"] != p["user"]["login"]})),
                            comments=d.get("comments", 0) + d.get("review_comments", 0)))
    prs = pd.DataFrame(pr_rows, columns=["number", "author", "title", "head", "base", "created", "merged",
                                         "merged_by", "reviews", "reviewers", "comments"])
    lc = {r["login"].lower(): r["key"] for r in roster if r["login"]}
    def to_member(lg):
        if not isinstance(lg, str):
            return lg
        return lc.get(lg.lower()) or match_member([lg], roster) or lg
    for col in ("author", "merged_by"):
        prs[col] = prs[col].map(to_member)
    prs["reviewers"] = prs["reviewers"].fillna("").map(
        lambda s: ",".join(to_member(x) for x in s.split(",") if x))
    prs.to_csv(out / "pull_requests.csv", index=False)
    runs = gh.get_all("/actions/runs")

    commits = resolve_identities(load_commits(repo_dir), list(api_commits.values()), roster)
    sha_br = branches_containing(repo_dir)
    rows = []
    for c in commits:
        raw, eff = effective_churn(c["files"])
        rows.append(dict(sha=c["sha"][:8], full_sha=c["sha"], member=c["member"], author_name=c["author_name"],
                         gh_login=c["gh_login"], date=c["date"], is_merge=c["is_merge"], subject=c["subject"],
                         n_files=len(c["files"]),
                         files_added=sum(1 for v in c["status"].values() if v == "A"),
                         additions=sum(a for _, a, _ in c["files"]), deletions=sum(d for _, _, d in c["files"]),
                         churn_code=raw, churn_eff=eff, branches=",".join(sorted(sha_br.get(c["sha"], []))),
                         files="; ".join(f for f, _, _ in c["files"]),
                         via_pr=c["sha"] in pr_shas,
                         conventional=bool(re.match(r"^(%s)(\(.+\))?!?:" % "|".join(CONV), c["subject"], re.I)),
                         **consistency(c)))
    df = pd.DataFrame(rows)
    if df.empty:
        res.update(status="empty", error="Repo belum memiliki commit.")
        return res
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df = df.sort_values("date")
    df.drop(columns="full_sha").to_csv(out / "commits_detail.csv", index=False)
    df = df[~df.member.isin(["__exclude__", "__bot__"])]
    nm = df[~df.is_merge]
    if nm.empty:
        res.update(status="empty", error="Tidak ada commit dari anggota.")
        return res
    members = [r["key"] for r in roster]
    unmapped = nm[nm.member.str.startswith("?")].groupby("member").agg(
        commits=("sha", "size"), nama_git=("author_name", lambda s: ", ".join(sorted(set(s)))))
    nmm = nm[nm.member.isin(members)]          # commit kerja anggota roster

    # ---------------- 1) jumlah commit ----------------
    per = pd.DataFrame(index=pd.Index(members, name="login"))
    g = nmm.groupby("member")
    per["commit_non_merge"] = g.size()
    per["commit_merge"] = df[df.is_merge & df.member.isin(members)].groupby("member").size()
    per["additions"] = g.additions.sum()
    per["deletions"] = g.deletions.sum()
    per["churn_kode"] = g.churn_code.sum()
    per["churn_efektif"] = g.churn_eff.sum()
    per["file_unik"] = g.files.apply(lambda s: len({f for x in s for f in x.split("; ") if f}))
    per["hari_aktif"] = g.date.apply(lambda s: s.dt.date.nunique())
    per["alias_git"] = df[df.member.isin(members)].groupby("member").author_name.apply(
        lambda s: ", ".join(sorted(set(s))))
    merged = prs[prs.merged.notna()]
    per["pr_dibuat"] = prs.groupby("author").size()
    per["pr_merged"] = merged.groupby("author").size()
    per["pr_merge_milik_lain"] = merged[merged.merged_by != merged.author].groupby("merged_by").size()
    rv = prs.reviewers.str.split(",").explode()
    per["review_diberikan"] = rv[rv.fillna("") != ""].value_counts()
    per["konsistensi_pesan"] = g.score.mean()
    per["pct_conventional"] = g.conventional.mean() * 100
    per["alias_git"] = per["alias_git"].fillna("")
    num = [c for c in per.columns if c not in ("alias_git", "konsistensi_pesan", "pct_conventional")]
    per[num] = per[num].fillna(0)

    # ---------------- 2) keseriusan ----------------
    first, last = nm.date.min(), nm.date.max()
    deadline = (pd.Timestamp(deadline_arg, tz="UTC") + timedelta(hours=23, minutes=59)) if deadline_arg else last
    span_days = max(1, (last.normalize() - first.normalize()).days + 1)
    daily = nm.groupby(nm.date.dt.date).size()
    active_days = len(daily)
    weeks_total = max(1, math.ceil(span_days / 7))
    weeks_active = nm.date.dt.strftime("%G-%V").nunique()
    gaps = pd.Series(sorted(pd.to_datetime(daily.index))).diff().dt.days.dropna()
    last48 = float((nm.date >= deadline - timedelta(hours=48)).mean())
    busiest = float(daily.max() / len(nm))
    try:
        on_default = set(git(repo_dir, "rev-list", default_branch).split())
    except subprocess.CalledProcessError:
        on_default = set()
    nm_def = nm[nm.full_sha.isin(on_default)] if on_default else nm
    via_pr = float(nm_def.via_pr.mean()) if len(nm_def) else 0.0
    tree = git(repo_dir, "ls-tree", "-r", "--name-only", default_branch) if on_default else ""
    ci_exists = bool(re.search(r"^\.github/workflows/.+\.ya?ml$", tree, re.M))
    tests_exist = bool(re.search(r"(^|/)tests?/.*\.py$|(^|/)test_[^/]*\.py$", tree, re.M))
    ci_runs = len(runs)
    ci_success = (sum(r.get("conclusion") == "success" for r in runs) / ci_runs) if ci_runs else 0.0
    members_active = float((per.commit_non_merge > 0).mean())
    commit_gini = gini(per.commit_non_merge)
    pr_reviewed = float((prs.reviews > 0).mean()) if len(prs) else 0.0
    msg_q = float(nm.score.fillna(0).mean())
    comp = [
        ("Keteraturan (hari aktif / rentang)", min(1, active_days / span_days / 0.5), 15,
         f"{active_days} hari aktif dari {span_days} hari"),
        ("Sebaran mingguan", weeks_active / weeks_total, 10, f"{weeks_active}/{weeks_total} minggu ada commit"),
        ("Tidak menumpuk di 1 hari", 1 - busiest, 10, f"hari tersibuk memuat {busiest:.0%} commit"),
        ("Tidak kebut di 48 jam terakhir", 1 - last48, 10, f"{last48:.0%} commit di 48 jam sebelum deadline"),
        ("Alur kerja branch + PR", via_pr, 15,
         f"{via_pr:.0%} commit di {default_branch} masuk lewat PR ({len(merged)}/{len(prs)} PR merged)"),
        ("Code review pada PR", pr_reviewed, 5, f"{pr_reviewed:.0%} PR punya review"),
        ("Seluruh anggota aktif & merata", (members_active + (1 - commit_gini)) / 2, 15,
         f"{members_active:.0%} anggota aktif, Gini commit {commit_gini:.2f}"),
        ("CI + tes otomatis", (ci_exists + tests_exist + ci_success) / 3, 10,
         f"CI {'ada' if ci_exists else 'tidak ada'}, tes {'ada' if tests_exist else 'tidak ada'}, "
         f"{ci_runs} run (sukses {ci_success:.0%})"),
        ("Kualitas pesan commit", msg_q, 10, f"rata-rata kesesuaian {msg_q:.2f}"),
    ]
    serious = sum(v * w for _, v, w, _ in comp)
    pd.DataFrame(comp, columns=["komponen", "nilai_0_1", "bobot", "keterangan"]).to_csv(out / "keseriusan.csv", index=False)

    # ---------------- 4) lembar kontribusi & faktor ----------------
    # Tugas dari nama branch yang memuat NIM / login / nama depan anggota,
    # mis. feat/123450019-training-mlflow atau feature/fabiola-cicd
    tasks = defaultdict(set)
    for b in branches:
        bl = norm(b)
        for r in roster:
            first_name = norm(r["nama"].split()[0]) if r["nama"].split() else ""
            hit = (r["nim"] and r["nim"] in b) or (norm(r["login"]) and norm(r["login"]) in bl) \
                or (len(first_name) > 3 and SequenceMatcher(None, first_name, bl[:len(first_name) + 8]).find_longest_match(
                    0, len(first_name), 0, len(bl[:len(first_name) + 8])).size >= len(first_name) - 1)
            if not hit:
                continue
            t = re.sub(r"^(feat(ure)?|fix|dev|branch)[/_-]", "", b, flags=re.I).replace(r["nim"], "")
            for tok in [r["login"]] + r["nama"].split():
                if len(tok) > 3:
                    t = re.sub(re.escape(tok[:-1]) + r"\w*", "", t, flags=re.I)
            t = re.sub(r"^[-_/ ]+|[-_/ ]+$", "", t)
            if t and not GENERIC_TASK.match(t):
                tasks[r["key"]].add(t)
    # Fallback: branch tugas tanpa NIM/nama (mis. feat/serving-api) → pemilik = pembuat PR terbanyak
    for b in branches:
        if b == default_branch or re.match(r"^(main|master|develop|dev|revert-)", b) or b.endswith(".md"):
            continue
        if any(re.search(re.escape(r["nim"]), b) for r in roster if r["nim"]):
            continue
        owners = prs[prs["head"] == b].author.value_counts()
        if len(owners) and owners.index[0] in members:
            t = re.sub(r"^(feat(ure)?|fix|dev|branch)[/_-]", "", b, flags=re.I)
            if t and not GENERIC_TASK.match(t) and not match_member([t], roster):
                tasks[owners.index[0]].add(t)
    per["tugas"] = [" + ".join(sorted(tasks.get(lg, []))) for lg in members]
    ful = []
    for lg in members:
        mine = nmm[nmm.member == lg]
        if len(mine) == 0:
            ful.append(0.0); continue
        if not tasks.get(lg):
            ful.append(None); continue
        words = {w for t in tasks[lg] for w in re.findall(r"[a-z]{2,}", t.lower())}
        tc = msg_cats(" ".join(words)) | words
        def on_task(r):
            return any((file_cats(f) & tc) or any(w in f.lower() for w in words if len(w) > 2)
                       for f in r.files.split("; ") if f)
        ful.append(round(float(mine.apply(on_task, axis=1).mean()), 3))
    per["pemenuhan_tugas"] = ful
    per["persen_klaim"] = 100 / len(members)

    S = pd.DataFrame(index=per.index)
    S["s_commit"] = share(per.commit_non_merge)
    S["s_churn"] = share(per.churn_efektif)
    S["s_file"] = share(per.file_unik)
    S["s_pr"] = share(per.pr_merged)
    kol = per.review_diberikan + per.pr_merge_milik_lain
    S["s_kolaborasi"] = share(kol) if kol.sum() > 0 else share((per.commit_non_merge > 0).astype(float))
    # anggota tanpa info tugas tapi punya commit dianggap memenuhi (1.0); tanpa commit = 0
    S["s_lembar"] = share(per.persen_klaim * per.pemenuhan_tugas.astype(float).fillna(1.0))
    w = dict(W)
    if per.pr_merged.sum() == 0:                # tidak ada PR: bobot PR dialihkan ke commit
        w["commit"] += w["pr"]; w["pr"] = 0.0
    S["share_gabungan"] = sum(S["s_" + k] * v for k, v in w.items())
    S["faktor_mentah"] = S.share_gabungan * len(members)
    S["faktor_kontribusi"] = S.faktor_mentah.clip(upper=1.0)
    result = per.join(S)
    result.to_csv(out / "kontributor.csv")

    # ---------------- grafik lokal ----------------
    days = pd.date_range(first.normalize(), last.normalize(), freq="D").tz_localize(None)
    pivot = nm.assign(d=nm.date.dt.tz_localize(None).dt.normalize()).pivot_table(
        index="d", columns="member", values="sha", aggfunc="count").reindex(days).fillna(0)
    fig, ax = plt.subplots(figsize=(11, 4))
    pivot.plot(kind="bar", stacked=True, ax=ax, width=0.85)
    ax.set_xticklabels([d.strftime("%d-%m") for d in pivot.index], rotation=45, fontsize=7)
    ax.set_title(f"Commit harian – {group}"); fig.tight_layout()
    fig.savefig(out / "intensitas_commit.png", dpi=120); plt.close(fig)

    # ---------------- ringkasan markdown lokal ----------------
    lab = nm.label.value_counts()
    flagged = nm[nm.label.isin(["Tidak sesuai", "Pesan generik", "Sebagian sesuai"])]
    md = [f"# {group} – `{owner}/{repo}`\n", f"**{judul}**\n",
          f"Branch {len(branches)} · commit {len(df)} ({len(nm)} non-merge) · PR {len(prs)} · "
          f"{first:%d %b %Y} – {last:%d %b %Y}\n",
          "## 1. Commit per anggota\n",
          result[["alias_git", "commit_non_merge", "commit_merge", "churn_kode", "file_unik", "hari_aktif",
                  "pr_dibuat", "pr_merged"]].to_markdown(),
          f"\n## 2. Keseriusan: **{serious:.1f}/100**\n",
          pd.DataFrame(comp, columns=["komponen", "nilai", "bobot", "keterangan"]).round(3).to_markdown(index=False),
          f"\n## 3. Kesesuaian pesan commit (rata-rata {msg_q:.2f})\n", lab.to_frame("jumlah").to_markdown(),
          "\n" + (flagged[["sha", "member", "subject", "label", "score"]].to_markdown(index=False) if len(flagged) else ""),
          "\n## 4. Faktor kontribusi\n",
          result[["tugas", "pemenuhan_tugas", "s_commit", "s_churn", "s_file", "s_pr", "s_kolaborasi",
                  "s_lembar", "share_gabungan", "faktor_kontribusi"]].round(3).to_markdown()]
    if len(unmapped):
        md += ["\n**Identitas git tak terpetakan ke roster:**\n", unmapped.to_markdown()]
    (out / "ringkasan.md").write_text("\n".join(md), encoding="utf-8")

    # ---------------- JSON untuk halaman web ----------------
    roster_by = {r["key"]: r for r in roster}
    R = lambda lg, c: result.at[lg, c]
    res.update(
        default_branch=default_branch,
        stats=dict(branches=len(branches), commits=len(df), commits_kerja=int(len(nm)),
                   commits_merge=int(df.is_merge.sum()), prs=len(prs), prs_merged=len(merged),
                   first=first.isoformat(), last=last.isoformat(), span_days=span_days,
                   active_days=active_days, max_gap=int(gaps.max()) if len(gaps) else 0,
                   ci=ci_exists, tests=tests_exist, ci_runs=ci_runs, ci_success=round(ci_success, 3),
                   via_pr=round(via_pr, 3), deadline=deadline.isoformat(), deadline_given=bool(deadline_arg)),
        keseriusan=dict(score=round(serious, 1),
                        components=[dict(nama=k, nilai=round(float(v), 3), bobot=w_, skor=round(float(v) * w_, 2),
                                         ket=e) for k, v, w_, e in comp]),
        kesesuaian=dict(mean=round(msg_q, 3), labels={k: int(v) for k, v in lab.items()},
                        flagged=[dict(sha=r.sha, member=r.member.lstrip("?"), subject=r.subject, label=r.label,
                                      score=nn(r.score)) for r in flagged.itertuples()]),
        bobot=w,
        members=[dict(nama=roster_by[lg]["nama"], nim=roster_by[lg]["nim"], login=roster_by[lg]["login"], key=lg,
                      alias=R(lg, "alias_git"),
                      commits=int(R(lg, "commit_non_merge")), merges=int(R(lg, "commit_merge")),
                      additions=int(R(lg, "additions")), deletions=int(R(lg, "deletions")),
                      churn=int(R(lg, "churn_kode")), files=int(R(lg, "file_unik")),
                      hari_aktif=int(R(lg, "hari_aktif")),
                      pr_dibuat=int(R(lg, "pr_dibuat")), pr_merged=int(R(lg, "pr_merged")),
                      review=int(R(lg, "review_diberikan") + R(lg, "pr_merge_milik_lain")),
                      konsistensi=nn(R(lg, "konsistensi_pesan")), conventional=nn(R(lg, "pct_conventional"), 1),
                      tugas=R(lg, "tugas"), pemenuhan=nn(R(lg, "pemenuhan_tugas")),
                      shares={k: nn(R(lg, "s_" + k)) for k in W},
                      share=nn(R(lg, "share_gabungan")), faktor_mentah=nn(R(lg, "faktor_mentah")),
                      faktor=nn(R(lg, "faktor_kontribusi"))) for lg in members],
        unmapped=[dict(identitas=k.lstrip("?"), nama_git=v.nama_git, commits=int(v.commits))
                  for k, v in unmapped.iterrows()],
        daily=dict(dates=[d.strftime("%Y-%m-%d") for d in pivot.index],
                   series={c.lstrip("?"): [int(x) for x in pivot[c]] for c in pivot.columns}),
    )
    print(f"   keseriusan {serious:.1f} | kesesuaian {msg_q:.2f} | "
          + ", ".join(f"{m['login']}={m['faktor']}" for m in res["members"]))
    if len(unmapped):
        print("   tak terpetakan:", dict(unmapped.commits))
    return res


# ============================================================================
ZW = re.compile(r"[\u200b-\u200f\u2060\ufeff\u00ad]")


def load_roster(path):
    """Baca roster CSV/TSV tanpa header: kelompok, nim, nama, login, judul, url.
    Membersihkan spasi, karakter tak terlihat, baris kosong, dan judul multi-baris."""
    first = open(path, encoding="utf-8").readline()
    sep = "\t" if "\t" in first else ","
    ros = pd.read_csv(path, sep=sep, header=None, dtype=str, quotechar='"',
                      names=["kelompok", "nim", "nama", "login", "judul", "url"]).fillna("")
    for c in ros.columns:
        ros[c] = ros[c].map(lambda v: re.sub(r"\s+", " ", ZW.sub("", str(v))).strip())
    ros["login"] = ros.login.str.lstrip("@")
    ros = ros[(ros.nama != "") | (ros.login != "")]                 # buang baris anggota kosong
    ros["key"] = [lg if lg else "~" + norm(nm) for lg, nm in zip(ros.login, ros.nama)]
    return ros


def roster_warnings(roster):
    """Deteksi login yang tampak tertukar / tidak cocok dengan nama di roster."""
    out = []
    for m in roster:
        if not m["nim"]:
            out.append(f"NIM {m['nama']} kosong di roster.")
        if not m["login"]:
            out.append(f"Akun GitHub {m['nama']} kosong di roster; dicocokkan lewat nama.")
            continue
        names_only = lambda xs: [{**x, "login": ""} for x in xs]      # bandingkan login dengan NAMA saja
        own = match_member([m["login"]], names_only([m]))
        other = match_member([m["login"]], names_only([x for x in roster if x is not m]))
        if not own and other:
            who = next(x["nama"] for x in roster if x["key"] == other)
            out.append(f"Login @{m['login']} tercatat milik {m['nama']}, tetapi lebih mirip nama {who} — "
                       "kemungkinan tertukar, mohon cek roster.")
    return out


def summarize_md(kelas, groups, generated):
    md = [f"# Ringkasan Evaluasi Proyek – kelas {kelas}\n", f"Dibuat {generated}\n",
          "| Kelompok | Repo | Status | Commit kerja | PR merged | Keseriusan | Kesesuaian pesan | Faktor anggota |",
          "|---|---|---|---|---|---|---|---|"]
    for g in groups:
        if g["status"] != "ok":
            md.append(f"| {g['kelompok']} | {g['repo']} | {g['error']} | | | | | |"); continue
        fk = "; ".join(f"{m['nama'].split()[0]} {m['faktor']:.2f}" for m in g["members"])
        md.append(f"| {g['kelompok']} | {g['repo']} | ok | {g['stats']['commits_kerja']} | "
                  f"{g['stats']['prs_merged']} | {g['keseriusan']['score']} | {g['kesesuaian']['mean']:.2f} | {fk} |")
    for g in groups:
        for w in g.get("roster_warnings", []):
            md.append(f"\n- **{g['kelompok']}**: {w}")
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rosters", nargs="*", help="file roster per kelas, mis. RA.csv RB.csv RC.csv "
                                               "(nama kelas = nama file). Default: semua R*.csv")
    ap.add_argument("--deadline", help="YYYY-MM-DD (default: tanggal commit terakhir tiap repo)")
    ap.add_argument("--only", help="hanya kelompok tertentu, mis. 'RB:Kelompok 1' atau 'Kelompok 1'")
    args = ap.parse_args()
    paths = [Path(p) for p in args.rosters] or sorted(BASE.glob("R*.csv"))

    token = get_token()
    gen = datetime.now().strftime("%Y-%m-%d %H:%M")
    out_json = BASE / "data" / "summary.json"
    # pertahankan kelas lain yang tidak diproses ulang kali ini
    old = {}
    if out_json.exists():
        try:
            old = {c["kelas"]: c for c in json.loads(out_json.read_text()).get("classes", [])}
        except Exception:
            old = {}
    classes = dict(old)
    for path in paths:
        kelas = path.stem
        ros = load_roster(path)
        groups = []
        for kel, g in ros.groupby("kelompok", sort=False):
            if args.only and args.only not in (kel, f"{kelas}:{kel}"):
                continue
            roster = g[["nim", "nama", "login", "key"]].to_dict("records")
            url, judul = g.url.iloc[0], g.judul.iloc[0]
            try:
                res = evaluate_group(kelas, kel, roster, url, judul, token, args.deadline)
            except Exception as e:                    # satu kelompok gagal tidak menghentikan yang lain
                import traceback; traceback.print_exc()
                res = dict(kelompok=kel, judul=judul, repo=url, url=None, status="error",
                           error=f"Gagal dianalisis: {e}",
                           members=[dict(nama=r["nama"], nim=r["nim"], login=r["login"], key=r["key"]) for r in roster])
            res["roster_warnings"] = roster_warnings(roster)
            for w in res["roster_warnings"]:
                print("   ⚠", w)
            groups.append(res)
        groups.sort(key=lambda x: int(re.sub(r"\D", "", x["kelompok"]) or 0))
        if args.only and kelas in old:                # gabungkan dengan hasil lama kelas ini
            keep = {g["kelompok"]: g for g in old[kelas]["groups"]}
            keep.update({g["kelompok"]: g for g in groups})
            groups = sorted(keep.values(), key=lambda x: int(re.sub(r"\D", "", x["kelompok"]) or 0))
        classes[kelas] = dict(kelas=kelas, generated=gen, groups=groups)
        (BASE / "output" / kelas).mkdir(parents=True, exist_ok=True)
        (BASE / "output" / kelas / "ringkasan_kelas.md").write_text(summarize_md(kelas, groups, gen), encoding="utf-8")

    payload = dict(mata_kuliah="Machine Learning Operations (MLOps)", generated=gen, bobot_faktor=W,
                   classes=[classes[k] for k in sorted(classes)])
    out_json.parent.mkdir(exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nSelesai →", out_json)


if __name__ == "__main__":
    main()
