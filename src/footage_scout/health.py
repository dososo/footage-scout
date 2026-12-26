"""Weekly source health. Results may only lower a source's status (active -> degraded -> retired); nothing here loosens the gate."""
import datetime as dt, hashlib, html, re

RETIRE_AFTER = 4


def week(d):
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def step(old, ok, error, terms, today):
    """One source, one run. Re-running in the same week replaces that week's result instead of counting twice."""
    w = week(today)
    n = old.get("failures", 0) if old else 0
    if old and old.get("week") == w:
        n = old.get("before", 0)
    d = dict(week=w, before=n, failures=0 if ok else n + 1, last_ok=today.isoformat() if ok else (old or {}).get("last_ok"),
             error=None if ok else str(error)[:300], terms_sha256=terms or (old or {}).get("terms_sha256"))
    # 旧版健康表只存一份哈希，迁移时锁定上次基线。仅人工审核可清除待审标记。
    old = old or {}
    reviewed = old.get("reviewed_sha256") or old.get("terms_sha256")
    if reviewed:
        d["reviewed_sha256"] = reviewed
    if pending(old) or (terms and reviewed and terms != reviewed):
        d["review_pending"] = True
    return d


def status(base, h):
    if base != "active" or not h or not h["failures"]:
        return base
    return "retired" if h["failures"] >= RETIRE_AFTER else "degraded"


def overlay(sources, health):
    """Apply a validated health file to the source table."""
    for i, h in health["sources"].items():
        if i in sources:
            sources[i] = dict(sources[i], status=status(sources[i]["status"], h))
            if pending(h):
                sources[i]["verify_status"] = "stale"
                if sources[i].get("gate_default") == "per_rules":
                    sources[i]["gate_default"] = "hold"
    return sources


def pending(h):
    return bool(h.get("review_pending") or
                (h.get("reviewed_sha256") and h["reviewed_sha256"] != h.get("terms_sha256")))


def terms_hash(page):
    t = re.sub(r"<(script|style|noscript)\b.*?</\1>|<!--.*?-->|<[^>]+>", " ", page, flags=re.S | re.I)
    t = re.sub(r"\s+", " ", html.unescape(t)).strip().casefold()
    return hashlib.sha256(t.encode()).hexdigest()
