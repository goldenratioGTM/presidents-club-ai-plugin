#!/usr/bin/env python3
"""Tests for todo_ledger.py. Run: python3 -m unittest test_todo_ledger -v (from this folder)."""
import copy
import unittest

import todo_ledger as tl

CAPS_FULL = {"mark_done": True, "store_evidence": True}
CAPS_NO_DONE = {"mark_done": False, "store_evidence": False}
SOURCES_OK = {"email": "ok", "call_recorder": "ok"}


def cand(**kw):
    base = {"title": "Send Acme the security report", "for_whom": "Dana Lee, Acme",
            "counterparty_email": "dana@acme.com", "source_type": "call", "source_id": "call-123",
            "quote": "I'll send you the security report by Friday.",
            "object_terms": ["security report"], "priority": "High"}
    base.update(kw)
    return base


def run(ledger=None, candidates=None, evidence=None, sources=None, caps=None, today="2026-12-17"):
    return tl.plan({"today": today, "ledger": copy.deepcopy(ledger or []),
                    "candidates": copy.deepcopy(candidates or []), "evidence": evidence or [],
                    "sources": SOURCES_OK if sources is None else sources,
                    "destination_caps": CAPS_FULL if caps is None else caps,
                    "first_run": not ledger})


def ledger_after(candidates, today="2026-12-16", **kw):
    return run(candidates=candidates, today=today, **kw)["ledger"]


class Keys(unittest.TestCase):
    def test_case_punctuation_and_spacing_do_not_change_the_key(self):
        a = tl.build_key(cand(quote="I'll send you the security report by Friday."))
        b = tl.build_key(cand(quote="  i’ll SEND you the security-report by friday "))
        self.assertEqual(a, b)

    def test_key_ignores_generated_title(self):
        self.assertEqual(tl.build_key(cand(title="Send Acme the security report")),
                         tl.build_key(cand(title="Share security report with Dana")))

    def test_reconnect_key_is_per_tool_not_per_day(self):
        self.assertEqual(tl.build_key({"kind": "reconnect", "tool": "Gmail"}), "system:reconnect:gmail")


class Reruns(unittest.TestCase):
    def test_rerun_same_window_creates_nothing(self):
        led = ledger_after([cand()])
        out = run(ledger=led, candidates=[cand()])
        self.assertEqual(out["create"], [])
        self.assertEqual(out["skip"][0]["reason"], "same source and same words")

    def test_duplicates_within_one_run_create_one_item(self):
        out = run(candidates=[cand(), cand(title="Email Dana the security report")])
        self.assertEqual(len(out["create"]), 1)
        self.assertEqual(len(out["skip"]), 1)

    def test_completed_item_is_not_recreated(self):
        led = ledger_after([cand()])
        led[0]["status"], led[0]["closed"] = "done", "2026-12-16"
        out = run(ledger=led, candidates=[cand()])
        self.assertEqual(out["create"], [])
        self.assertEqual(out["skip"][0]["matched_status"], "done")

    def test_item_closed_by_hand_but_unsynced_is_not_recreated(self):
        led = ledger_after([cand()])
        led[0]["status"], led[0]["closed"] = "done_unsynced", "2026-12-16"
        self.assertEqual(run(ledger=led, candidates=[cand()])["create"], [])


class WordingChanges(unittest.TestCase):
    def test_same_call_new_wording_and_quote_span_is_matched(self):
        led = ledger_after([cand()])
        changed = cand(title="Get Dana the SOC 2 security report",
                       quote="Yeah, I'll get you that security report.",
                       object_terms=["security report", "SOC 2"])
        out = run(ledger=led, candidates=[changed])
        self.assertEqual(out["create"], [])
        self.assertEqual(out["skip"][0]["reason"], "same source, wording changed")
        self.assertIn(tl.build_key(changed), out["ledger"][0]["aliases"])

    def test_alias_makes_the_next_rerun_an_exact_match(self):
        led = ledger_after([cand()])
        changed = cand(quote="Yeah, I'll get you that security report.")
        led2 = run(ledger=led, candidates=[changed])["ledger"]
        out = run(ledger=led2, candidates=[changed])
        self.assertEqual(out["skip"][0]["reason"], "same source and same words")

    def test_restated_in_a_later_email_to_same_person_is_matched(self):
        led = ledger_after([cand()])
        email = cand(source_type="email", source_id="thread-9", quote="Will send the security report shortly",
                     title="Send Dana security report")
        out = run(ledger=led, candidates=[email])
        self.assertEqual(out["create"], [])
        self.assertEqual(out["skip"][0]["reason"], "same person and action, raised again elsewhere")

    def test_legacy_v1_task_without_quote_hash_is_matched(self):
        legacy = [{"id": "legacy01", "key": "call:call-123:send-acme-security-report", "aliases": [],
                   "status": "open", "created": "2026-12-15", "title": "Send Acme the security report",
                   "kind": "commitment", "source_type": "call", "source_id": "call-123",
                   "for_whom": "Dana Lee, Acme", "counterparty_email": "dana@acme.com"}]
        out = run(ledger=legacy, candidates=[cand()])
        self.assertEqual(out["create"], [])


class DistinctItems(unittest.TestCase):
    def test_different_action_in_same_call_is_created(self):
        led = ledger_after([cand()])
        other = cand(title="Book Acme a pricing workshop", quote="Let me set up a pricing workshop.",
                     object_terms=["pricing workshop"])
        self.assertEqual(len(run(ledger=led, candidates=[other])["create"]), 1)

    def test_same_action_for_another_person_is_created(self):
        led = ledger_after([cand()])
        other = cand(source_type="email", source_id="thread-77", counterparty_email="sam@globex.com",
                     for_whom="Sam, Globex", quote="I'll send the security report")
        self.assertEqual(len(run(ledger=led, candidates=[other])["create"]), 1)

    def test_old_match_beyond_21_days_is_created(self):
        led = ledger_after([cand()], today="2026-11-01")
        later = cand(source_type="email", source_id="thread-5", quote="sending the security report")
        out = run(ledger=led, candidates=[later], today="2026-12-17")
        self.assertEqual(len(out["create"]), 1)


class AmbiguousMatches(unittest.TestCase):
    def test_repeat_of_a_closed_item_from_another_source_is_surfaced_not_created(self):
        led = ledger_after([cand()])
        led[0]["status"], led[0]["closed"] = "done", "2026-12-16"
        again = cand(source_type="email", source_id="thread-12", quote="can you resend the security report?")
        out = run(ledger=led, candidates=[again])
        self.assertEqual(out["create"], [])
        self.assertEqual(len(out["ambiguous"]), 1)

    def test_partly_similar_action_same_call_is_surfaced(self):
        led = ledger_after([cand(object_terms=["security report", "pentest"])])
        near = cand(title="Send Acme the pentest letter", quote="and the pentest letter too",
                    object_terms=["pentest", "letter"])
        out = run(ledger=led, candidates=[near])
        self.assertEqual(out["create"], [])
        self.assertEqual(len(out["ambiguous"]), 1)


def open_item():
    return ledger_after([cand()])


def ev(led, **kw):
    base = {"ledger_id": led[0]["id"], "kind": "sent_message", "authored_by_person": True,
            "recipient_match": True, "object_match": "exact", "after_commitment": True,
            "url": "https://mail.example.com/thread/abc"}
    base.update(kw)
    return base


class Completion(unittest.TestCase):
    def test_clear_sent_mail_evidence_closes_and_keeps_link(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led)])
        self.assertEqual(out["close"][0]["evidence_url"], "https://mail.example.com/thread/abc")
        self.assertTrue(out["close"][0]["write_evidence"])
        self.assertEqual(out["ledger"][0]["status"], "done")
        self.assertEqual(out["ledger"][0]["evidence_url"], "https://mail.example.com/thread/abc")

    def test_counterparty_confirmation_on_a_call_closes(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, kind="counterparty_confirmation", authored_by_person=False)])
        self.assertEqual(len(out["close"]), 1)

    def test_reply_item_closes_on_any_reply_in_thread(self):
        led = ledger_after([cand(kind="reply", source_type="email", source_id="t-1",
                                 quote="Can you confirm the start date?", title="Reply to Dana")])
        out = run(ledger=led, evidence=[ev(led, kind="reply_in_thread", object_match="none")])
        self.assertEqual(len(out["close"]), 1)

    def test_draft_scheduled_and_restated_promise_never_close(self):
        led = open_item()
        for kind in ("draft", "scheduled_send", "restated_promise", "calendar_invite"):
            out = run(ledger=led, evidence=[ev(led, kind=kind)])
            self.assertEqual(out["close"], [], kind)
            self.assertEqual(out["possible_done"], [], kind)
            self.assertEqual(out["ledger"][0]["status"], "open", kind)

    def test_partial_object_match_stays_open_and_is_surfaced(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, object_match="partial")])
        self.assertEqual(out["close"], [])
        self.assertEqual(len(out["possible_done"]), 1)
        self.assertEqual(out["ledger"][0]["status"], "open")

    def test_wrong_recipient_stays_open_and_is_surfaced(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, recipient_match=False)])
        self.assertEqual(out["close"], [])
        self.assertEqual(len(out["possible_done"]), 1)

    def test_evidence_before_the_commitment_is_ignored(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, after_commitment=False)])
        self.assertEqual(out["close"], [])
        self.assertEqual(out["possible_done"], [])

    def test_someone_elses_message_does_not_close(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, authored_by_person=False)])
        self.assertEqual(out["close"], [])

    def test_clear_evidence_beats_weaker_evidence(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led, kind="draft"), ev(led, object_match="partial"), ev(led)])
        self.assertEqual(len(out["close"]), 1)


class DestinationLimits(unittest.TestCase):
    def test_destination_that_cannot_mark_done_leaves_task_open_and_lists_it(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led)], caps=CAPS_NO_DONE)
        self.assertEqual(out["close"], [])
        self.assertEqual(out["close_manual"][0]["evidence_url"], "https://mail.example.com/thread/abc")
        self.assertEqual(out["ledger"][0]["status"], "done_unsynced")
        self.assertEqual(len(out["waiting_for_tick"]), 1)
        self.assertTrue(any("cannot mark tasks done" in l for l in out["limitations"]))
        # and it is not recreated on a rerun
        self.assertEqual(run(ledger=out["ledger"], candidates=[cand()], caps=CAPS_NO_DONE)["create"], [])

    def test_waiting_for_tick_list_stops_after_7_days(self):
        led = open_item()
        led = run(ledger=led, evidence=[ev(led)], caps=CAPS_NO_DONE)["ledger"]
        self.assertEqual(run(ledger=led, caps=CAPS_NO_DONE, today="2026-12-27")["waiting_for_tick"], [])

    def test_destination_without_a_link_field_notes_the_limit(self):
        led = open_item()
        out = run(ledger=led, evidence=[ev(led)], caps={"mark_done": True, "store_evidence": False})
        self.assertFalse(out["close"][0]["write_evidence"])
        self.assertTrue(any("cannot hold a link" in l for l in out["limitations"]))


class MissingConnectors(unittest.TestCase):
    def test_failed_source_creates_one_reconnect_item_not_one_per_day(self):
        first = run(sources={"email": "failed", "call_recorder": "ok"})
        self.assertEqual(len(first["create"]), 1)
        second = run(ledger=first["ledger"], sources={"email": "failed", "call_recorder": "ok"},
                     today="2026-12-18")
        self.assertEqual(second["create"], [])

    def test_reconnect_item_closes_when_source_reads_again(self):
        led = run(sources={"email": "failed"})["ledger"]
        out = run(ledger=led, sources={"email": "ok"}, today="2026-12-18")
        self.assertEqual(len(out["close"]), 1)
        self.assertEqual(out["ledger"][0]["status"], "done")

    def test_unconnected_completion_source_is_named_and_items_stay_open(self):
        led = open_item()
        out = run(ledger=led, sources={"email": "not_configured", "call_recorder": "ok"})
        self.assertEqual(out["ledger"][0]["status"], "open")
        self.assertTrue(any(l.startswith("email is not connected") for l in out["limitations"]))

    def test_nothing_readable_closes_nothing_and_says_so(self):
        led = open_item()
        out = run(ledger=led, evidence=[], sources={"email": "failed"})
        self.assertEqual(out["close"], [])
        self.assertTrue(any("No completion source" in l for l in out["limitations"]))


class WordForms(unittest.TestCase):
    def test_saved_terms_still_match_on_the_next_run(self):
        for noun in ("access process", "business cases", "invoices", "pricing", "addresses"):
            led = ledger_after([cand(object_terms=[noun])])
            out = run(ledger=led, candidates=[cand(object_terms=[noun], quote="other words, same thing")])
            self.assertEqual(out["create"], [], noun)
            self.assertEqual(len(out["skip"]), 1, noun)

    def test_singular_and_plural_match(self):
        for one, many in (("invoice", "invoices"), ("policy", "policies"), ("box", "boxes"),
                          ("note", "notes"), ("process", "processes"), ("report", "reports")):
            self.assertEqual(tl.terms(one), tl.terms(many))

    def test_numbers_tell_two_documents_apart(self):
        self.assertNotEqual(tl.terms("SOC 1"), tl.terms("SOC 2"))
        led = ledger_after([cand(object_terms=["SOC 1"])])
        out = run(ledger=led, candidates=[cand(object_terms=["SOC 2"], quote="and the SOC 2")])
        self.assertEqual(out["skip"], [])


class NewRequestAfterClosing(unittest.TestCase):
    def closed(self):
        led = ledger_after([cand(source_type="email", source_id="t-1")], today="2026-11-30")
        led[0]["status"], led[0]["closed"] = "done", "2026-12-01"
        return led

    def again(self, **kw):
        return cand(source_type="email", source_id="t-1", **kw)

    def test_later_ask_in_the_same_thread_is_surfaced(self):
        out = run(ledger=self.closed(), candidates=[
            self.again(quote="Please send the updated report", said_on="2026-12-16")])
        self.assertEqual((out["create"], out["skip"]), ([], []))
        self.assertEqual(len(out["ambiguous"]), 1)

    def test_same_words_said_again_later_are_surfaced(self):
        out = run(ledger=self.closed(), candidates=[self.again(said_on="2026-12-16")])
        self.assertEqual(out["skip"], [])
        self.assertEqual(len(out["ambiguous"]), 1)

    def test_old_words_reread_after_closing_are_skipped(self):
        out = run(ledger=self.closed(), candidates=[
            self.again(quote="I'll get you that report", said_on="2026-11-30")])
        self.assertEqual((out["create"], out["ambiguous"]), ([], []))
        self.assertEqual(len(out["skip"]), 1)

    def test_reworded_without_a_date_is_surfaced_not_dropped(self):
        out = run(ledger=self.closed(), candidates=[self.again(quote="I'll get you that report")])
        self.assertEqual(len(out["ambiguous"]), 1)


class SamePerson(unittest.TestCase):
    def test_name_only_on_the_call_then_address_in_email(self):
        led = ledger_after([cand(counterparty_email=None)])
        out = run(ledger=led, candidates=[cand(source_type="email", source_id="t-2", quote="sending it")])
        self.assertEqual(out["create"], [])
        self.assertEqual(len(out["skip"]), 1)

    def test_partial_name_is_surfaced_not_merged(self):
        led = ledger_after([cand(counterparty_email=None, for_whom="Dana, Acme")])
        out = run(ledger=led, candidates=[cand(source_type="email", source_id="t-2", quote="sending it")])
        self.assertEqual((out["create"], out["skip"]), ([], []))
        self.assertEqual(len(out["ambiguous"]), 1)


class LedgerFromASheet(unittest.TestCase):
    """A sheet returns every cell as text, blank cells as "", and only the documented columns."""
    COLUMNS = ("id key aliases status created closed kind title for_whom counterparty_email source_type "
               "source_id source_url object_terms due_date priority evidence_url dest_ref").split()

    def sheet(self, ledger):
        def cell(v):
            return "; ".join(v) if isinstance(v, list) else ("" if v is None else str(v))
        return [{c: cell(e.get(c)) for c in self.COLUMNS} for e in ledger]

    def test_round_trip_matches_reworded_and_aliased_items(self):
        led = ledger_after([cand()])
        changed = cand(quote="Yeah, I'll get you that security report.")
        led = self.sheet(run(ledger=self.sheet(led), candidates=[changed])["ledger"])
        out = run(ledger=led, candidates=[cand(), changed])
        self.assertEqual(out["create"], [])
        self.assertEqual([s["reason"] for s in out["skip"]], ["same source and same words"] * 2)

    def test_reconnect_item_still_closes(self):
        led = self.sheet(run(sources={"email": "failed"})["ledger"])
        self.assertEqual(len(run(ledger=led, sources={"email": "ok"})["close"]), 1)

    def test_blank_or_odd_dates_do_not_crash(self):
        for value in ("", None, "12/15/2026", "2026-12-15T08:17:00Z"):
            led = ledger_after([cand(source_id="call-1")])
            led[0]["created"] = value
            out = run(ledger=led, candidates=[cand(source_type="email", source_id="t-3", quote="sending it")])
            self.assertEqual(out["create"], [], value)
            led[0].update(status="done_unsynced", closed=value)
            self.assertEqual(len(run(ledger=led, caps=CAPS_NO_DONE)["ledger"]), 1, value)


class RepeatOutage(unittest.TestCase):
    def test_a_second_outage_gets_its_own_reminder(self):
        led = run(sources={"email": "failed"}, today="2026-12-01")["ledger"]
        led = run(ledger=led, sources={"email": "ok"}, today="2026-12-02")["ledger"]
        second = run(ledger=led, sources={"email": "failed"}, today="2026-12-10")
        self.assertEqual(len(second["create"]), 1)
        self.assertEqual(len({e["id"] for e in second["ledger"]}), 2)
        third = run(ledger=second["ledger"], sources={"email": "failed"}, today="2026-12-11")
        self.assertEqual(third["create"], [])


class EmptyLedger(unittest.TestCase):
    """An empty ledger passed by mistake would add every known item a second time."""

    def test_missing_or_empty_ledger_is_refused(self):
        for doc in ({}, {"ledger": []}, {"ledger": None}):
            with self.assertRaises(SystemExit):
                tl.plan(dict(doc, today="2026-12-17", candidates=[cand()], sources=SOURCES_OK,
                             destination_caps=CAPS_FULL))

    def test_first_run_may_start_empty(self):
        self.assertEqual(len(run(candidates=[cand()])["create"]), 1)


class Pruning(unittest.TestCase):
    def test_open_items_are_never_pruned_closed_ones_after_180_days(self):
        led = open_item() + ledger_after([cand(source_id="call-9", quote="I'll share the roadmap",
                                               object_terms=["roadmap"])])
        led[1]["status"], led[1]["closed"] = "done", "2026-01-01"
        out = run(ledger=led, today="2026-12-17")
        self.assertEqual([e["status"] for e in out["ledger"]], ["open"])


if __name__ == "__main__":
    unittest.main()
