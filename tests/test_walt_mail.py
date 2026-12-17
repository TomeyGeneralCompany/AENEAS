"""Comprehensive unit and HTTP integration tests for WALT Mail."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from walt_mail.imap_sync import sync_mailbox_once, test_imap_connection, validate_imap_host
from walt_mail.presets import PRESET_BY_ID, list_presets
from walt_mail.rules import BucketRule, classify_message, load_rules, save_rules
from walt_mail.server import WaltMailApp, create_server
from walt_mail.store import MailStore, UNBUCKETED_ID


class _FakeIMAP:
    def __init__(self, messages: dict[bytes, tuple[bytes, bytes]], *, fail_login: bool = False):
        self.messages = messages
        self.fail_login = fail_login
        self.logged_out = False

    def login(self, user, password):
        if self.fail_login:
            raise RuntimeError("AUTHENTICATIONFAILED invalid credentials")
        return "OK", [b"Logged in"]

    def select(self, folder, readonly=True):
        return "OK", [str(len(self.messages)).encode()]

    def response(self, code):
        if code == "UIDVALIDITY":
            return "UIDVALIDITY", [b"998877"]
        return code, [None]

    def uid(self, cmd, *args):
        if cmd == "search":
            return "OK", [b" ".join(self.messages.keys())]
        if cmd == "fetch":
            uid = args[0]
            flags_b, raw_b = self.messages[uid]
            return "OK", [(b"1 (UID " + uid + b" FLAGS (" + flags_b + b") RFC822 {100}", raw_b), b")"]
        raise AssertionError(f"Unexpected IMAP command: {cmd}")

    def logout(self):
        self.logged_out = True
        return "BYE", [b"bye"]


def _raw_email(*, sender: str, subject: str, body: str, html_only: bool = False) -> bytes:
    if html_only:
        return (
            f"From: {sender}\r\n"
            f"Subject: {subject}\r\n"
            f"Date: Thu, 17 Dec 2026 10:15:00 +0000\r\n"
            f"Message-ID: <{abs(hash((sender, subject)))}@example.com>\r\n"
            f"Content-Type: text/html; charset=utf-8\r\n\r\n"
            f"<html><body><script>alert(1)</script><p>{body}</p></body></html>"
        ).encode("utf-8")
    return (
        f"From: {sender}\r\n"
        f"Subject: {subject}\r\n"
        f"Date: Thu, 17 Dec 2026 10:15:00 +0000\r\n"
        f"Message-ID: <{abs(hash((sender, subject)))}@example.com>\r\n"
        f"Content-Type: text/plain; charset=utf-8\r\n\r\n"
        f"{body}"
    ).encode("utf-8")


class TestPresetsAndSecurity(unittest.TestCase):
    def test_required_provider_presets_present(self):
        ids = {p["id"] for p in list_presets()}
        for required in ("gmail", "yahoo", "outlook", "gmx", "custom"):
            self.assertIn(required, ids)
        self.assertEqual(PRESET_BY_ID["gmail"].imap_host, "imap.gmail.com")
        self.assertEqual(PRESET_BY_ID["yahoo"].imap_host, "imap.mail.yahoo.com")
        self.assertEqual(PRESET_BY_ID["outlook"].imap_host, "outlook.office365.com")
        self.assertEqual(PRESET_BY_ID["gmx"].imap_host, "imap.gmx.com")
        for pid in ("gmail", "yahoo", "outlook", "gmx"):
            self.assertTrue(PRESET_BY_ID[pid].app_password_url.startswith("https://"))
            self.assertGreaterEqual(len(PRESET_BY_ID[pid].steps), 3)

    def test_ssrf_blocks_private_and_loopback_hosts(self):
        for bad_host in ("127.0.0.1", "localhost", "169.254.169.254", "10.0.0.5", "192.168.1.10", "box.local"):
            with self.assertRaises(ValueError):
                validate_imap_host(bad_host, 993)
        with self.assertRaises(ValueError):
            validate_imap_host("imap.gmail.com", 70000)


class TestRuleEngine(unittest.TestCase):
    def test_any_all_sender_and_exclude_matching(self):
        rules = [
            BucketRule.from_dict({
                "id": "b-any",
                "name": "Quotes",
                "keywords": ["quote", "estimate"],
                "match_mode": "any",
            }),
            BucketRule.from_dict({
                "id": "b-all",
                "name": "Stripe Paid",
                "keywords": ["receipt", "paid"],
                "match_mode": "all",
                "sender_filter": "@stripe.com",
            }),
            BucketRule.from_dict({
                "id": "b-excl",
                "name": "No Newsletters",
                "keywords": ["sale"],
                "exclude_keywords": ["unsubscribe"],
            }),
        ]

        m1 = {"sender_email": "billing@stripe.com", "sender_name": "Stripe", "subject": "Payment Receipt", "body_text": "Invoice paid in full"}
        hits1 = classify_message(m1, rules)
        self.assertEqual([h["bucket_id"] for h in hits1], ["b-all"])

        m2 = {"sender_email": "billing@stripe.com", "sender_name": "Stripe", "subject": "Payment Receipt", "body_text": "Pending review"}
        hits2 = classify_message(m2, rules)
        self.assertEqual(hits2, [])

        m3 = {"sender_email": "promo@shop.com", "sender_name": "Shop", "subject": "Big Sale", "body_text": "Click unsubscribe to stop"}
        self.assertEqual(classify_message(m3, rules), [])

        m4 = {"sender_email": "client@example.com", "sender_name": "Jane", "subject": "Need an estimate", "body_text": "Please call back"}
        self.assertEqual([h["bucket_id"] for h in classify_message(m4, rules)], ["b-any"])

    def test_rules_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "rules.json"
            rules = load_rules(p)
            self.assertTrue(p.is_file())
            self.assertGreaterEqual(len(rules), 3)
            rules.append(BucketRule.from_dict({"name": "VIP", "keywords": ["contract"], "sender_filter": "@vip.org"}))
            save_rules(p, rules)
            reloaded = load_rules(p)
            self.assertEqual(len(reloaded), len(rules))
            self.assertEqual(reloaded[-1].name, "VIP")


class TestImapSyncAndStore(unittest.TestCase):
    def test_sync_dedup_unread_badges_and_html_stripping(self):
        fake_msgs = {
            b"101": (b"", _raw_email(sender="Bob Builder <bob@acme.com>", subject="Urgent quote needed", body="Please send estimate ASAP")),
            b"102": (b"\\Seen", _raw_email(sender="PayPal <service@paypal.com>", subject="Your receipt", body="Payment confirmed <b onclick=evil()>thanks</b>", html_only=True)),
            b"103": (b"", _raw_email(sender="Friend <hi@example.org>", subject="Weekend plans", body="Want to grab lunch Saturday?")),
        }
        old_flag = os.environ.get("WALT_MAIL_ALLOW_LOCAL_IMAP")
        os.environ["WALT_MAIL_ALLOW_LOCAL_IMAP"] = "1"
        try:
            with tempfile.TemporaryDirectory() as td:
                store = MailStore(td)
                rules = load_rules(store.rules_path)
                store.save_settings({
                    "provider": "gmail",
                    "imap_host": "127.0.0.1",
                    "imap_port": 993,
                    "imap_user": "owner@gmail.com",
                    "app_password": "abcd efgh ijkl mnop",
                })
                self.assertEqual(store.get_app_password(), "abcdefghijklmnop")
                self.assertNotIn("app_password", store.get_settings())
                self.assertTrue(store.get_settings()["has_password"])

                res = sync_mailbox_once(store, rules, imap_factory=lambda h, p: _FakeIMAP(fake_msgs))
                self.assertTrue(res["ok"])
                self.assertEqual(res["imported"], 3)

                res2 = sync_mailbox_once(store, rules, imap_factory=lambda h, p: _FakeIMAP(fake_msgs))
                self.assertEqual(res2["imported"], 0)

                dash = store.dashboard_state(rules)
                self.assertEqual(dash["total_messages"], 3)
                self.assertEqual(dash["total_unread"], 2)

                by_id = {b["id"]: b for b in dash["buckets"]}
                self.assertEqual(by_id["urgent-requests"]["unread_count"], 1)
                self.assertEqual(by_id["invoices-receipts"]["total_count"], 1)
                self.assertEqual(by_id["invoices-receipts"]["unread_count"], 0)
                self.assertEqual(by_id[UNBUCKETED_ID]["unread_count"], 1)

                msg2_id = by_id["invoices-receipts"]["messages"][0]["id"]
                full_msg2 = store.get_message(msg2_id)
                self.assertNotIn("alert(1)", full_msg2["body_text"])
                self.assertIn("Payment confirmed", full_msg2["body_text"])

                bad = test_imap_connection(
                    host="127.0.0.1", port=993, user="owner@gmail.com", password="wrong",
                    provider="gmail", imap_factory=lambda h, p: _FakeIMAP({}, fail_login=True),
                )
                self.assertFalse(bad["ok"])
                self.assertIn("App Password", bad["message"])
        finally:
            if old_flag is None:
                os.environ.pop("WALT_MAIL_ALLOW_LOCAL_IMAP", None)
            else:
                os.environ["WALT_MAIL_ALLOW_LOCAL_IMAP"] = old_flag


class TestHttpServerApi(unittest.TestCase):
    def test_full_http_lifecycle(self):
        fake_msgs = {
            b"201": (b"", _raw_email(sender="Lead <lead@client.io>", subject="Quote request", body="Need pricing")),
        }
        old_flag = os.environ.get("WALT_MAIL_ALLOW_LOCAL_IMAP")
        os.environ["WALT_MAIL_ALLOW_LOCAL_IMAP"] = "1"
        try:
            with tempfile.TemporaryDirectory() as td:
                app = WaltMailApp(data_dir=td, imap_factory=lambda h, p: _FakeIMAP(fake_msgs))
                srv = create_server(app, host="127.0.0.1", port=0)
                port = srv.server_address[1]
                t = threading.Thread(target=srv.serve_forever, daemon=True)
                t.start()
                base = f"http://127.0.0.1:{port}"
                try:
                    html_txt = urllib.request.urlopen(f"{base}/").read().decode()
                    self.assertIn("WALT Mail", html_txt)
                    self.assertIn("Who is your email with?", html_txt)
                    self.assertIn("Add a New Bucket", html_txt)
                    with urllib.request.urlopen(f"{base}/api/health") as hresp:
                        hdata = json.loads(hresp.read().decode("utf-8"))
                        self.assertTrue(hdata["ok"])
                        self.assertEqual(hdata["app"], "walt_mail")
                    png = urllib.request.urlopen(f"{base}/brand/tomey.png").read()
                    self.assertTrue(png.startswith(b"\x89PNG"))

                    evil_req = urllib.request.Request(
                        f"{base}/api/sync",
                        method="POST",
                        data=b"{}",
                        headers={"Origin": "https://evil.example"},
                    )
                    with self.assertRaises(urllib.error.HTTPError) as ctx:
                        urllib.request.urlopen(evil_req)
                    self.assertEqual(ctx.exception.code, 403)

                    def post_json(path, payload, method="POST"):
                        req = urllib.request.Request(
                            f"{base}{path}",
                            method=method,
                            data=json.dumps(payload).encode(),
                            headers={"Content-Type": "application/json", "X-Requested-With": "WALT-Mail"},
                        )
                        return json.loads(urllib.request.urlopen(req).read().decode())

                    post_json("/api/settings", {
                        "provider": "gmx",
                        "imap_host": "127.0.0.1",
                        "imap_port": 993,
                        "imap_user": "user@gmx.com",
                        "app_password": "secret-app-password",
                    })
                    sync_res = post_json("/api/sync", {})
                    self.assertTrue(sync_res["ok"])
                    self.assertEqual(sync_res["imported"], 1)

                    created = post_json("/api/rules", {
                        "name": "Pricing Leads",
                        "keywords": "pricing, quote",
                        "match_mode": "all",
                        "sender_filter": "@client.io",
                    })
                    self.assertTrue(created["ok"])
                    rid = created["rule"]["id"]

                    state = json.loads(urllib.request.urlopen(f"{base}/api/state").read().decode())
                    self.assertNotIn("secret-app-password", json.dumps(state))
                    bucket_map = {b["id"]: b for b in state["dashboard"]["buckets"]}
                    self.assertEqual(bucket_map[rid]["unread_count"], 1)

                    post_json(f"/api/buckets/{rid}/read", {})
                    state2 = json.loads(urllib.request.urlopen(f"{base}/api/state").read().decode())
                    bucket_map2 = {b["id"]: b for b in state2["dashboard"]["buckets"]}
                    self.assertEqual(bucket_map2[rid]["unread_count"], 0)

                    del_req = urllib.request.Request(f"{base}/api/rules/{rid}", method="DELETE")
                    del_res = json.loads(urllib.request.urlopen(del_req).read().decode())
                    self.assertTrue(del_res["ok"])
                finally:
                    srv.shutdown()
                    srv.server_close()
        finally:
            if old_flag is None:
                os.environ.pop("WALT_MAIL_ALLOW_LOCAL_IMAP", None)
            else:
                os.environ["WALT_MAIL_ALLOW_LOCAL_IMAP"] = old_flag


if __name__ == "__main__":
    unittest.main()
