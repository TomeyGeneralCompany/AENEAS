"""Comprehensive unit and HTTP integration tests for AENEAS."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from aeneas.imap_sync import sync_mailbox_once, test_imap_connection, validate_imap_host
from aeneas.presets import PRESET_BY_ID, list_presets
from aeneas.rules import BucketRule, classify_message, load_rules, save_rules
from aeneas.license_guard import (
    EXPECTED_COVENANT_SHA256,
    check_runtime_guard,
    ed25519_public_key,
    issue_offline_license,
    verify_and_activate_key,
    verify_covenant_integrity,
)
from aeneas.server import AeneasApp, create_server
from aeneas.store import MailStore, UNBUCKETED_ID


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
        old_flag = os.environ.get("AENEAS_ALLOW_LOCAL_IMAP")
        os.environ["AENEAS_ALLOW_LOCAL_IMAP"] = "1"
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
                os.environ.pop("AENEAS_ALLOW_LOCAL_IMAP", None)
            else:
                os.environ["AENEAS_ALLOW_LOCAL_IMAP"] = old_flag


class TestHttpServerApi(unittest.TestCase):
    def test_full_http_lifecycle(self):
        fake_msgs = {
            b"201": (b"", _raw_email(sender="Lead <lead@client.io>", subject="Quote request", body="Need pricing")),
        }
        old_flag = os.environ.get("AENEAS_ALLOW_LOCAL_IMAP")
        old_prod = os.environ.get("AENEAS_GUMROAD_PRODUCT_ID")
        os.environ["AENEAS_ALLOW_LOCAL_IMAP"] = "1"
        os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = "prod_test_aeneas_123"
        gumroad_calls = []

        def fake_gumroad(product_id, license_key, increment_uses_count=False):
            gumroad_calls.append((product_id, license_key, increment_uses_count))
            return 200, {
                "success": True,
                "uses": 1 if increment_uses_count else 0,
                "purchase": {
                    "email": "grandma@example.com",
                    "refunded": False,
                    "chargebacked": False,
                    "disputed": False,
                },
            }

        try:
            with tempfile.TemporaryDirectory() as td:
                app = AeneasApp(
                    data_dir=td,
                    imap_factory=lambda h, p: _FakeIMAP(fake_msgs),
                    gumroad_post_fn=fake_gumroad,
                )
                srv = create_server(app, host="127.0.0.1", port=0)
                port = srv.server_address[1]
                t = threading.Thread(target=srv.serve_forever, daemon=True)
                t.start()
                base = f"http://127.0.0.1:{port}"
                try:
                    html_txt = urllib.request.urlopen(f"{base}/").read().decode()
                    self.assertIn("AENEAS", html_txt)
                    self.assertIn("AENEAS", html_txt)
                    self.assertIn("License", html_txt)
                    with urllib.request.urlopen(f"{base}/api/health") as hresp:
                        hdata = json.loads(hresp.read().decode("utf-8"))
                        self.assertTrue(hdata["ok"])
                        self.assertEqual(hdata["app"], "aeneas")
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
                            headers={"Content-Type": "application/json", "X-Requested-With": "AENEAS"},
                        )
                        return json.loads(urllib.request.urlopen(req).read().decode())

                    # Verify license lock returns HTTP 402 before activation
                    locked_req = urllib.request.Request(
                        f"{base}/api/sync",
                        method="POST",
                        data=b"{}",
                        headers={"Content-Type": "application/json", "X-Requested-With": "AENEAS"},
                    )
                    with self.assertRaises(urllib.error.HTTPError) as lock_ctx:
                        urllib.request.urlopen(locked_req)
                    self.assertEqual(lock_ctx.exception.code, 402)
                    lock_body = json.loads(lock_ctx.exception.read().decode())
                    self.assertTrue(lock_body.get("license_locked"))

                    # Activate with Gumroad key (2-phase probe -> commit)
                    act_res = post_json("/api/license/activate", {"license_key": "ABCD1234-EF567890-AABBCCDD-11223344"})
                    self.assertTrue(act_res["ok"])
                    self.assertEqual(len(gumroad_calls), 2)
                    self.assertEqual(gumroad_calls[0][2], False)
                    self.assertEqual(gumroad_calls[1][2], True)

                    lic_state = json.loads(urllib.request.urlopen(f"{base}/api/license").read().decode())
                    self.assertTrue(lic_state["ok"])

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
                os.environ.pop("AENEAS_ALLOW_LOCAL_IMAP", None)
            else:
                os.environ["AENEAS_ALLOW_LOCAL_IMAP"] = old_flag
            if old_prod is None:
                os.environ.pop("AENEAS_GUMROAD_PRODUCT_ID", None)
            else:
                os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = old_prod


class TestLicenseGuard(unittest.TestCase):
    def test_covenant_integrity_passes(self):
        ok, digest, issues = verify_covenant_integrity()
        self.assertTrue(ok, f"Covenant integrity failed: {issues}")
        self.assertEqual(digest, EXPECTED_COVENANT_SHA256)
        self.assertEqual(issues, [])

    def test_gumroad_two_phase_and_hardware_binding(self):
        old_prod = os.environ.get("AENEAS_GUMROAD_PRODUCT_ID")
        os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = "prod_aeneas_standalone"
        calls = []

        def fake_post(pid, key, increment_uses_count=False):
            calls.append((pid, key, increment_uses_count))
            return 200, {
                "success": True,
                "uses": 1 if increment_uses_count else 0,
                "purchase": {"email": "buyer@example.com", "refunded": False, "chargebacked": False, "disputed": False},
            }

        try:
            with tempfile.TemporaryDirectory() as td:
                lic_file = Path(td) / "license.key"
                res = verify_and_activate_key(
                    "11112222-33334444-55556666-77778888",
                    lic_file,
                    expected_machine_id="AEN-HW-AAAA-BBBB-CCCC-DDDD",
                    post_fn=fake_post,
                )
                self.assertTrue(res["ok"])
                self.assertEqual(len(calls), 2)
                self.assertTrue(lic_file.read_text(encoding="utf-8").startswith("AEN-GUM1."))

                # Offline verification passes on same machine
                offline_ok = check_runtime_guard(lic_file, expected_machine_id="AEN-HW-AAAA-BBBB-CCCC-DDDD")
                self.assertTrue(offline_ok["ok"])
                self.assertEqual(offline_ok["license"]["licensee"], "buyer@example.com")

                # Copying receipt to another machine fails hardware binding
                wrong_hw = check_runtime_guard(lic_file, expected_machine_id="AEN-HW-9999-8888-7777-6666")
                self.assertFalse(wrong_hw["ok"])
                self.assertEqual(wrong_hw["code"], "ERR-HW-MISMATCH")
        finally:
            if old_prod is None:
                os.environ.pop("AENEAS_GUMROAD_PRODUCT_ID", None)
            else:
                os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = old_prod

    def test_gumroad_revoked_and_max_uses_never_commit(self):
        old_prod = os.environ.get("AENEAS_GUMROAD_PRODUCT_ID")
        os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = "prod_aeneas_standalone"
        try:
            with tempfile.TemporaryDirectory() as td:
                lic_file = Path(td) / "license.key"

                # Refunded purchase
                revoked_calls = []
                def fake_refunded(pid, key, increment_uses_count=False):
                    revoked_calls.append(increment_uses_count)
                    return 200, {"success": True, "uses": 0, "purchase": {"refunded": True}}

                r1 = verify_and_activate_key("11112222-33334444-55556666-77778888", lic_file, post_fn=fake_refunded)
                self.assertFalse(r1["ok"])
                self.assertEqual(r1["code"], "ERR-GUMROAD-REVOKED")
                self.assertEqual(revoked_calls, [False])

                # Max uses reached
                used_calls = []
                def fake_maxed(pid, key, increment_uses_count=False):
                    used_calls.append(increment_uses_count)
                    return 200, {"success": True, "uses": 2, "purchase": {"refunded": False}}

                r2 = verify_and_activate_key("11112222-33334444-55556666-77778888", lic_file, post_fn=fake_maxed)
                self.assertFalse(r2["ok"])
                self.assertEqual(r2["code"], "ERR-GUMROAD-USES-EXCEEDED")
                self.assertEqual(used_calls, [False])
        finally:
            if old_prod is None:
                os.environ.pop("AENEAS_GUMROAD_PRODUCT_ID", None)
            else:
                os.environ["AENEAS_GUMROAD_PRODUCT_ID"] = old_prod

    def test_ed25519_offline_key_sign_verify_and_tamper_reject(self):
        seed_hex = "01" * 32
        pub = ed25519_public_key(bytes.fromhex(seed_hex))
        mid = "AEN-HW-1234-5678-9ABC-DEF0"
        token = issue_offline_license(seed_hex, mid, "Tomey VIP")
        self.assertTrue(token.startswith("AEN1."))
        with tempfile.TemporaryDirectory() as td:
            lic_file = Path(td) / "license.key"
            res = verify_and_activate_key(token, lic_file, expected_machine_id=mid, public_key_bytes=pub)
            self.assertTrue(res["ok"])
            self.assertEqual(res["payload"]["licensee"], "Tomey VIP")

            # Tamper with signature -> rejected
            tampered = token[:-4] + ("AAAA" if not token.endswith("AAAA") else "BBBB")
            bad = verify_and_activate_key(tampered, lic_file, expected_machine_id=mid, public_key_bytes=pub)
            self.assertFalse(bad["ok"])


if __name__ == "__main__":
    unittest.main()
