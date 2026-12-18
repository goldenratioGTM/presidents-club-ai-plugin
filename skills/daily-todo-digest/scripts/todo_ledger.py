#!/usr/bin/env python3
"""Ledger for the daily to-do digest: stable dedupe and evidence-based completion.

Standard library only. Reads one JSON document on stdin (or a file path as the first
argument) and prints a plan as JSON. It never calls a connector: the run gathers the
inputs, this script decides, and the run carries out the plan.

Input:
  today            "YYYY-MM-DD"
  ledger           every item the digest has ever issued for this person, open or closed
  first_run        true only when the saved ledger was read and truly has no rows
  candidates       to-dos extracted in this run's window, each with said_on (YYYY-MM-DD)
  evidence         completion evidence found for open ledger items
  sources          {"email": "ok" | "failed" | "not_configured", ...}
  destination_caps {"mark_done": bool, "store_evidence": bool}

Output: create, skip, ambiguous, close, close_manual, possible_done, limitations and the
updated ledger, which the run saves back where it keeps the ledger.
"""
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date

LEDGER_VERSION = 2
SAME_SOURCE_MATCH = 0.5        # same thread or call: wording changed, same commitment
SAME_SOURCE_AMBIGUOUS = 0.25
CROSS_SOURCE_MATCH = 0.6       # same counterparty, another thread or call
CROSS_SOURCE_AMBIGUOUS = 0.4
CROSS_SOURCE_DAYS = 21
PRUNE_CLOSED_AFTER_DAYS = 180

NOT_EVIDENCE = {"draft", "scheduled_send", "restated_promise", "calendar_invite"}
BY_PERSON = {"sent_message", "reply_in_thread", "transcript_statement", "slack_message"}
CLOSED = {"done", "done_unsynced", "dropped"}

STOPWORDS = set("""
a an the and or but to of for on in at by with from about into over as is are was were be been
this that these those it its i me my we our you your they them their he she his her
will shall would should can could may might must do does did done have has had
please just also again then now today tomorrow yesterday asap soon next week
send sent share shared get got check follow followup up back reply respond confirm let know
loop circle touch base look over review go see make sure ill well im
""".split())


def normalize_text(text):
    text = unicodedata.normalize("NFKC", text or "").lower()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def stem(word):
    """Fold plural and verb endings so "invoice" and "invoices" agree."""
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 4 and word.endswith(("sses", "xes", "ches", "shes")):
        word = word[:-2]
    elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    for suffix in ("ing", "ed"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    return word[:-1] if len(word) > 3 and word.endswith("e") else word


def terms(*texts):
    out = set()
    for t in texts:
        for w in normalize_text(t).split():
            if w not in STOPWORDS and (len(w) > 1 or w.isdigit()):
                out.add(stem(w))
    return out


def sha1(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def quote_hash(quote):
    return sha1(normalize_text(quote))[:8]


def build_key(c):
    """Anchor on the source and the verbatim words in it, never on the generated title."""
    if c.get("kind") == "reconnect":
        return "system:reconnect:%s" % normalize_text(c.get("tool", "")).replace(" ", "-")
    anchor = c.get("quote") or c.get("title", "")
    return "%s:%s:%s" % (c["source_type"], c["source_id"], quote_hash(anchor))


def item_id(key):
    return sha1(key)[:8]


def as_list(value):
    """A sheet returns lists as text: accept "a; b", a JSON array or a real list."""
    if isinstance(value, str):
        if value.strip().startswith("["):
            return json.loads(value)
        return [v.strip() for v in value.split(";") if v.strip()]
    return list(value) if isinstance(value, (list, tuple)) else [str(value)] if value else []


def item_terms(x):
    given = as_list(x.get("object_terms"))
    if given:
        return terms(" ".join(given))
    return terms(x.get("title", ""))


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def same_person(a, b):
    """Return "yes", "maybe" or "no". A call often gives only a name, an email an address."""
    mail_a, mail_b = [(x.get("counterparty_email") or "").strip().lower() for x in (a, b)]
    if mail_a and mail_a == mail_b:
        return "yes"
    name_a, name_b = [set(normalize_text(x.get("for_whom")).split()) for x in (a, b)]
    if not name_a or not name_b:
        return "no"
    if name_a == name_b:
        return "maybe" if mail_a and mail_b else "yes"
    if not (mail_a and mail_b) and (name_a <= name_b or name_b <= name_a):
        return "maybe"
    return "no"


def to_date(value):
    """A date, or None when the cell is blank or not in YYYY-MM-DD form."""
    try:
        return date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None


def days_between(a, b):
    """Days apart, or 0 when either date is unknown, so an undated item counts as recent."""
    a, b = to_date(a), to_date(b)
    return abs((b - a).days) if a and b else 0


def new_since_closed(candidate, entry):
    """True, False, or None when a date is missing and nobody can tell."""
    said, closed = to_date(candidate.get("said_on")), to_date(entry.get("closed"))
    return said >= closed if said and closed else None


def load_entry(e):
    e = dict(e)
    e["aliases"] = as_list(e.get("aliases"))
    e["object_terms"] = as_list(e.get("object_terms"))
    e["status"] = normalize_text(e.get("status") or "open").replace(" ", "_")
    e["id"] = e.get("id") or item_id(e["key"])
    return e


def reconnect_key(tool, ledger):
    """One key per outage: a tool that breaks again after being fixed gets a new reminder."""
    base = key = build_key({"kind": "reconnect", "tool": tool})
    used, n = {e["key"] for e in ledger}, 2
    while key in used:
        key, n = "%s:%d" % (base, n), n + 1
    return key


def match(candidate, ledger):
    """Return (decision, entry, score, reason). decision: exact | same | ambiguous | none."""
    if candidate.get("kind") == "reconnect":
        for e in ledger:
            if e.get("kind") == "reconnect" and e["source_id"] == candidate["source_id"] and e["status"] == "open":
                return "exact", e, 1.0, "already waiting for this tool to be reconnected"
        return "none", None, 0.0, ""
    key = build_key(candidate)
    best = ("none", None, 0.0, "")
    repeated = "said after that item was closed: a new request?"
    for e in ledger:
        if key == e["key"] or key in e["aliases"]:
            if e["status"] in CLOSED and new_since_closed(candidate, e):
                best = ("ambiguous", e, 1.0, repeated)
                continue
            return "exact", e, 1.0, "same source and same words"
    cand_terms = item_terms(candidate)
    for e in ledger:
        if e.get("kind") == "reconnect":
            continue
        score = jaccard(cand_terms, item_terms(e))
        same_source = (e.get("source_type"), e.get("source_id")) == (
            candidate["source_type"], candidate["source_id"])
        if same_source:
            if score >= SAME_SOURCE_MATCH:
                if e["status"] in CLOSED and new_since_closed(candidate, e) is not False:
                    found = ("ambiguous", e, score, repeated)
                else:
                    found = ("same", e, score, "same source, wording changed")
            elif score >= SAME_SOURCE_AMBIGUOUS:
                found = ("ambiguous", e, score, "same source, partly similar action")
            else:
                continue
        else:
            person = same_person(candidate, e)
            if person == "no" or days_between(e.get("created"), candidate.get("seen")) > CROSS_SOURCE_DAYS:
                continue
            if score >= CROSS_SOURCE_MATCH:
                if e["status"] in CLOSED:
                    found = ("ambiguous", e, score,
                             "same person and action as a closed item: a repeat or a new request")
                elif person == "maybe":
                    found = ("ambiguous", e, score, "same action, probably the same person")
                else:
                    found = ("same", e, score, "same person and action, raised again elsewhere")
            elif score >= CROSS_SOURCE_AMBIGUOUS:
                found = ("ambiguous", e, score, "same person, partly similar action")
            else:
                continue
        rank = {"same": 2, "ambiguous": 1}
        if (rank[found[0]], found[2]) > (rank.get(best[0], 0), best[2]):
            best = found
    return best


def judge(entry, items):
    """Return ("done" | "possible" | "none", evidence, reason) for one open entry."""
    best = ("none", None, "no evidence found")
    for ev in items:
        kind = ev.get("kind")
        if kind in NOT_EVIDENCE:
            if best[0] == "none":
                best = ("none", ev, "%s is not completion" % kind.replace("_", " "))
            continue
        if not ev.get("after_commitment"):
            continue
        if entry.get("kind") == "reconnect":
            if kind == "source_read_ok":
                return ("done", ev, "the source was read successfully")
            continue
        obj = ev.get("object_match", "none")
        by_person = kind in BY_PERSON and ev.get("authored_by_person")
        confirmed = kind == "counterparty_confirmation"
        if entry.get("kind") == "reply" and kind == "reply_in_thread" and ev.get("authored_by_person"):
            return ("done", ev, "they replied in the thread")
        if (by_person or confirmed) and ev.get("recipient_match") and obj == "exact":
            return ("done", ev, "delivered to the right person, after the commitment")
        if (by_person or confirmed) and (obj == "partial" or (obj == "exact" and not ev.get("recipient_match"))):
            best = ("possible", ev, "evidence is incomplete: %s" % (
                "object only partly matches" if obj == "partial" else "recipient does not match"))
    return best


def plan(doc):
    today = doc["today"]
    if not doc.get("ledger") and not doc.get("first_run"):
        sys.exit("The ledger is missing or empty, so every known item would be added again. Load the saved "
                 "ledger. Only if you read it back and it truly has no rows, set first_run to true.")
    ledger = [load_entry(e) for e in doc.get("ledger") or []]
    caps = doc.get("destination_caps", {})
    sources = doc.get("sources", {})
    out = {"ledger_version": LEDGER_VERSION, "create": [], "skip": [], "ambiguous": [],
           "close": [], "close_manual": [], "possible_done": [], "limitations": []}

    # 1. Reconnect items for failed sources, one per tool, never one per day.
    for tool, state in sorted(sources.items()):
        if state == "failed":
            doc.setdefault("candidates", []).append({
                "kind": "reconnect", "tool": tool, "priority": "High",
                "title": "Reconnect %s so your to-do digest can read it" % tool,
                "source_type": "system", "source_id": tool, "seen": today})
        elif state == "ok":
            for e in ledger:
                if e.get("kind") == "reconnect" and e["source_id"] == tool and e["status"] == "open":
                    doc.setdefault("evidence", []).append({
                        "ledger_id": e["id"], "kind": "source_read_ok", "after_commitment": True,
                        "url": "", "note": "%s read on %s" % (tool, today)})

    # 2. Reconcile open items against evidence.
    by_item = {}
    for ev in doc.get("evidence", []):
        by_item.setdefault(ev["ledger_id"], []).append(ev)
    readable = [s for s, v in sources.items() if v == "ok"]
    for e in ledger:
        if e["status"] != "open":
            continue
        verdict, ev, reason = judge(e, by_item.get(e["id"], []))
        if verdict == "done":
            e["evidence_url"] = ev.get("url", "")
            e["evidence_note"] = ev.get("note", reason)
            e["closed"] = today
            row = {"id": e["id"], "title": e["title"], "evidence_url": e["evidence_url"],
                   "reason": reason, "dest_ref": e.get("dest_ref")}
            if caps.get("mark_done"):
                e["status"] = "done"
                row["write_evidence"] = bool(caps.get("store_evidence"))
                out["close"].append(row)
            else:
                e["status"] = "done_unsynced"
                out["close_manual"].append(row)
        elif verdict == "possible":
            out["possible_done"].append({"id": e["id"], "title": e["title"],
                                         "evidence_url": ev.get("url", ""), "reason": reason})
    if not readable:
        out["limitations"].append("No completion source could be read, so no item was closed.")
    for s, v in sorted(sources.items()):
        if v == "not_configured":
            out["limitations"].append("%s is not connected: items it would prove done stay open." % s)
    if not caps.get("mark_done"):
        out["limitations"].append("The destination cannot mark tasks done: listed items need ticking by hand.")
    elif not caps.get("store_evidence"):
        out["limitations"].append("The destination cannot hold a link: evidence is kept in the ledger and this summary.")

    # 3. Dedupe new candidates against the whole ledger, closed items included.
    for c in doc.get("candidates", []):
        c.setdefault("seen", today)
        decision, e, score, reason = match(c, ledger)
        key = reconnect_key(c["tool"], ledger) if c.get("kind") == "reconnect" else build_key(c)
        if decision in ("exact", "same"):
            if decision == "same" and key not in e["aliases"]:
                e["aliases"].append(key)
            out["skip"].append({"title": c.get("title"), "matched_id": e["id"],
                                "matched_status": e["status"], "reason": reason, "score": round(score, 2)})
            continue
        if decision == "ambiguous":
            out["ambiguous"].append({"title": c.get("title"), "source_url": c.get("source_url"),
                                     "possible_id": e["id"], "possible_title": e["title"],
                                     "possible_status": e["status"], "reason": reason,
                                     "score": round(score, 2)})
            continue
        new = {"id": item_id(key), "key": key, "aliases": [], "status": "open", "created": today,
               "title": c.get("title"), "kind": c.get("kind", "commitment"),
               "source_type": c["source_type"], "source_id": c["source_id"],
               "source_url": c.get("source_url"), "for_whom": c.get("for_whom"),
               "counterparty_email": c.get("counterparty_email"),
               "object_terms": as_list(c.get("object_terms")), "due_date": c.get("due_date"),
               "priority": c.get("priority", "Medium")}
        ledger.append(new)
        out["create"].append({k: new[k] for k in (
            "id", "key", "title", "for_whom", "due_date", "priority", "source_url")})

    # 4. Prune long-closed items; open items are never pruned.
    out["ledger"] = [e for e in ledger if e["status"] not in CLOSED
                     or not e.get("closed") or days_between(e["closed"], today) <= PRUNE_CLOSED_AFTER_DAYS]
    out["waiting_for_tick"] = [{"id": e["id"], "title": e["title"], "evidence_url": e.get("evidence_url")}
                               for e in out["ledger"] if e["status"] == "done_unsynced"
                               and days_between(e["closed"], today) <= 7]
    return out


def main():
    raw = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    json.dump(plan(json.loads(raw)), sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
