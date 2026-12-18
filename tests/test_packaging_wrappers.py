"""Verification tests for Linux, ChromeOS, macOS, and Windows AENEAS wrappers."""
from __future__ import annotations

import json
from pathlib import Path
import plistlib
import subprocess
import tempfile
import threading
import unittest
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

from aeneas.server import AeneasApp, create_server

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "packaging"


class TestDesktopWrappers(unittest.TestCase):
    def test_all_six_wrapper_directories_exist(self):
        for platform_dir in ("linux", "chromeos", "macos", "windows", "android", "kaios"):
            d = PKG / platform_dir
            self.assertTrue(d.is_dir(), f"Missing wrapper directory: {d}")
            self.assertTrue((d / "README.md").is_file(), f"Missing README.md in {d}")

    def test_linux_wrapper_files_and_xml_valid(self):
        linux_dir = PKG / "linux"
        for name in (
            "aeneas-linux-launcher.sh",
            "build-linux.sh",
            "com.tomeygeneral.aeneas.desktop",
            "com.tomeygeneral.aeneas.metainfo.xml",
            "com.tomeygeneral.aeneas.yml",
            "aeneas.service",
        ):
            self.assertTrue((linux_dir / name).is_file(), f"Missing Linux wrapper file: {name}")

        # Validate AppStream XML parses cleanly
        tree = ET.parse(linux_dir / "com.tomeygeneral.aeneas.metainfo.xml")
        root = tree.getroot()
        self.assertEqual(root.findtext("id"), "com.tomeygeneral.aeneas")
        self.assertEqual(root.findtext("name"), "AENEAS")

    def test_chromeos_wrapper_files_and_manifest_valid(self):
        cros_dir = PKG / "chromeos"
        for name in (
            "aeneas-chromeos-launcher.sh",
            "build-chromeos.sh",
            "chromeos-install.sh",
            "com.tomeygeneral.aeneas.chromeos.desktop",
            "manifest.webmanifest",
            "sw.js",
        ):
            self.assertTrue((cros_dir / name).is_file(), f"Missing ChromeOS wrapper file: {name}")

        manifest = json.loads((cros_dir / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "com.tomeygeneral.aeneas")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["theme_color"], "#d8001b")
        self.assertTrue(manifest["icons"])

    def test_macos_wrapper_files_and_plists_valid(self):
        mac_dir = PKG / "macos"
        for name in (
            "Info.plist",
            "entitlements.plist",
            "entitlements-mas.plist",
            "make-icns.sh",
            "aeneas-macos-launcher.sh",
            "build-macos.sh",
        ):
            self.assertTrue((mac_dir / name).is_file(), f"Missing macOS wrapper file: {name}")

        info = plistlib.loads((mac_dir / "Info.plist").read_bytes())
        self.assertEqual(info["CFBundleIdentifier"], "com.tomeygeneral.aeneas")
        self.assertEqual(info["CFBundleExecutable"], "AENEAS")
        self.assertTrue(info["NSAppTransportSecurity"]["NSAllowsLocalNetworking"])

        ent = plistlib.loads((mac_dir / "entitlements.plist").read_bytes())
        self.assertTrue(ent["com.apple.security.network.client"])
        mas = plistlib.loads((mac_dir / "entitlements-mas.plist").read_bytes())
        self.assertTrue(mas["com.apple.security.app-sandbox"])

    def test_windows_wrapper_files_and_msix_manifest_valid(self):
        win_dir = PKG / "windows"
        for name in (
            "aeneas.iss",
            "AppxManifest.xml",
            "version_info.txt",
            "aeneas-windows-launcher.cmd",
            "build-windows.ps1",
        ):
            self.assertTrue((win_dir / name).is_file(), f"Missing Windows wrapper file: {name}")

        tree = ET.parse(win_dir / "AppxManifest.xml")
        root = tree.getroot()
        self.assertTrue(root.tag.endswith("Package"))
        iss_text = (win_dir / "aeneas.iss").read_text(encoding="utf-8")
        self.assertIn("TomeyGeneralAeneasMutex", iss_text)
        self.assertIn("AENEAS-Windows-v1.0.0-Setup", iss_text)

    def test_shell_scripts_pass_bash_syntax_check(self):
        scripts = [
            PKG / "build-deb.sh",
            PKG / "linux" / "aeneas-linux-launcher.sh",
            PKG / "linux" / "build-linux.sh",
            PKG / "chromeos" / "aeneas-chromeos-launcher.sh",
            PKG / "chromeos" / "build-chromeos.sh",
            PKG / "chromeos" / "chromeos-install.sh",
            PKG / "macos" / "make-icns.sh",
            PKG / "macos" / "aeneas-macos-launcher.sh",
            PKG / "macos" / "build-macos.sh",
        ]
        for script in scripts:
            res = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"bash -n failed for {script}: {res.stderr}")

    def test_server_serves_chromeos_pwa_manifest_and_service_worker(self):
        with tempfile.TemporaryDirectory() as td:
            app = AeneasApp(data_dir=td, bypass_license=True)
            server = create_server(app, host="127.0.0.1", port=0)
            port = server.server_address[1]
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/manifest.webmanifest", timeout=3) as r:
                    self.assertEqual(r.status, 200)
                    data = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(data["id"], "com.tomeygeneral.aeneas")
                    self.assertEqual(data["display"], "standalone")
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/sw.js", timeout=3) as r:
                    self.assertEqual(r.status, 200)
                    body = r.read().decode("utf-8")
                    self.assertIn("serviceWorker" if False else "addEventListener", body)
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=3) as r:
                    html = r.read().decode("utf-8")
                    self.assertIn('rel="manifest"', html)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
