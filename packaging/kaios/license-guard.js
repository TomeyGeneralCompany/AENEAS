/* AENEAS KaiOS Gumroad v2 License Guard (ES5 compatible with KaiOS 2.5 & 3.0) */
(function (global) {
  "use strict";

  var RECEIPT_KEY = "aeneas_kaios_license_receipt_v1";
  var DEVICE_KEY = "aeneas_kaios_device_id_v1";
  var RECEIPT_PREFIX = "AEN-GUM1.";
  var SEAL_PEPPER = "TomeyGeneral::AENEAS::2Thess3:3::GumroadHardwareSeal::v1";

  var GUMROAD_VERIFY_URL = "https://api.gumroad.com/v2/licenses/verify";
  var GUMROAD_MAX_USES = 2;
  var PURCHASE_URL = "https://tomeygeneral.gumroad.com";
  var SUPPORT_EMAIL = "tomeygeneral@gmail.com";

  // Paste your Gumroad Product ID(s) here before uploading to the KaiStore publisher portal.
  var GUMROAD_PRODUCT_IDS = {
    aeneas_standalone: "-UQskYLewFDnE5Sm17GsyA==",
    complete_suite: "fp-4_o-iAw3HhV2jhskIKw=="
  };

  // Pure-ES5 SHA-256 (returns Uint8Array of 32 bytes)
  var K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];

  function strToBytes(str) {
    var utf8 = unescape(encodeURIComponent(str));
    var out = new Array(utf8.length);
    for (var i = 0; i < utf8.length; i++) out[i] = utf8.charCodeAt(i) & 0xff;
    return out;
  }

  function rotr(n, x) { return (x >>> n) | (x << (32 - n)); }

  function sha256Bytes(bytes) {
    var msg = bytes.slice(0);
    var bitLen = msg.length * 8;
    msg.push(0x80);
    while ((msg.length % 64) !== 56) msg.push(0);
    var hi = Math.floor(bitLen / 4294967296);
    var lo = bitLen >>> 0;
    msg.push((hi >>> 24) & 0xff, (hi >>> 16) & 0xff, (hi >>> 8) & 0xff, hi & 0xff);
    msg.push((lo >>> 24) & 0xff, (lo >>> 16) & 0xff, (lo >>> 8) & 0xff, lo & 0xff);

    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var w = new Array(64);
    for (var i = 0; i < msg.length; i += 64) {
      var j;
      for (j = 0; j < 16; j++) {
        w[j] = ((msg[i + j * 4] << 24) | (msg[i + j * 4 + 1] << 16) | (msg[i + j * 4 + 2] << 8) | msg[i + j * 4 + 3]) >>> 0;
      }
      for (j = 16; j < 64; j++) {
        var s0 = rotr(7, w[j - 15]) ^ rotr(18, w[j - 15]) ^ (w[j - 15] >>> 3);
        var s1 = rotr(17, w[j - 2]) ^ rotr(19, w[j - 2]) ^ (w[j - 2] >>> 10);
        w[j] = (w[j - 16] + s0 + w[j - 7] + s1) >>> 0;
      }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (j = 0; j < 64; j++) {
        var S1 = rotr(6, e) ^ rotr(11, e) ^ rotr(25, e);
        var ch = (e & f) ^ ((~e) & g);
        var t1 = (h + S1 + ch + K[j] + w[j]) >>> 0;
        var S0 = rotr(2, a) ^ rotr(13, a) ^ rotr(22, a);
        var maj = (a & b) ^ (a & c) ^ (b & c);
        var t2 = (S0 + maj) >>> 0;
        h = g; g = f; f = e; e = (d + t1) >>> 0;
        d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      H[0] = (H[0] + a) >>> 0; H[1] = (H[1] + b) >>> 0; H[2] = (H[2] + c) >>> 0; H[3] = (H[3] + d) >>> 0;
      H[4] = (H[4] + e) >>> 0; H[5] = (H[5] + f) >>> 0; H[6] = (H[6] + g) >>> 0; H[7] = (H[7] + h) >>> 0;
    }
    var out = [];
    for (var k = 0; k < 8; k++) {
      out.push((H[k] >>> 24) & 0xff, (H[k] >>> 16) & 0xff, (H[k] >>> 8) & 0xff, H[k] & 0xff);
    }
    return out;
  }

  function hmacSha256Hex(keyBytes, msgBytes) {
    var key = keyBytes.length > 64 ? sha256Bytes(keyBytes) : keyBytes.slice(0);
    while (key.length < 64) key.push(0);
    var oPad = [], iPad = [];
    for (var i = 0; i < 64; i++) {
      oPad.push(key[i] ^ 0x5c);
      iPad.push(key[i] ^ 0x36);
    }
    var inner = sha256Bytes(iPad.concat(msgBytes));
    var outer = sha256Bytes(oPad.concat(inner));
    var hex = "";
    for (var j = 0; j < outer.length; j++) {
      var h = outer[j].toString(16);
      hex += (h.length < 2 ? "0" + h : h);
    }
    return hex;
  }

  function bytesToHex(bytes) {
    var s = "";
    for (var i = 0; i < bytes.length; i++) {
      var h = bytes[i].toString(16).toUpperCase();
      s += (h.length < 2 ? "0" + h : h);
    }
    return s;
  }

  function b64uEncode(str) {
    return btoa(unescape(encodeURIComponent(str))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function b64uDecode(b64u) {
    var s = b64u.replace(/-/g, "+").replace(/_/g, "/");
    while (s.length % 4) s += "=";
    return decodeURIComponent(escape(atob(s)));
  }

  function getMachineId() {
    var existing = "";
    try { existing = localStorage.getItem(DEVICE_KEY) || ""; } catch (e) {}
    if (/^AEN-HW-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}$/.test(existing)) {
      return existing;
    }
    var seed = "aeneas-kaios|" + navigator.userAgent + "|" + String(Date.now()) + "|" + String(Math.random());
    var hex = bytesToHex(sha256Bytes(strToBytes(seed))).slice(0, 16);
    var mid = "AEN-HW-" + hex.slice(0, 4) + "-" + hex.slice(4, 8) + "-" + hex.slice(8, 12) + "-" + hex.slice(12, 16);
    try { localStorage.setItem(DEVICE_KEY, mid); } catch (e) {}
    return mid;
  }

  function configuredProducts() {
    var list = [];
    for (var k in GUMROAD_PRODUCT_IDS) {
      if (Object.prototype.hasOwnProperty.call(GUMROAD_PRODUCT_IDS, k)) {
        var pid = (GUMROAD_PRODUCT_IDS[k] || "").trim();
        if (pid) list.push({ tier: k, product_id: pid });
      }
    }
    return list;
  }

  function computeSeal(payloadB64, machineId) {
    var secret = sha256Bytes(strToBytes(SEAL_PEPPER + "|" + machineId));
    return hmacSha256Hex(secret, strToBytes(payloadB64));
  }

  function verifyReceipt(receipt) {
    var mid = getMachineId();
    if (!receipt || receipt.indexOf(RECEIPT_PREFIX) !== 0) {
      return { ok: false, error_code: "ERR-NO-LICENSE", reason: "Enter your Gumroad license key to unlock AENEAS.", machine_id: mid, purchase_url: PURCHASE_URL, support_email: SUPPORT_EMAIL };
    }
    var parts = receipt.slice(RECEIPT_PREFIX.length).split(".");
    if (parts.length !== 2) {
      return { ok: false, error_code: "ERR-LICENSE-FORMAT", reason: "Saved license receipt is malformed.", machine_id: mid, purchase_url: PURCHASE_URL, support_email: SUPPORT_EMAIL };
    }
    var expected = computeSeal(parts[0], mid);
    if (parts[1] !== expected) {
      return { ok: false, error_code: "ERR-HW-MISMATCH", reason: "License receipt does not match this phone.", machine_id: mid, purchase_url: PURCHASE_URL, support_email: SUPPORT_EMAIL };
    }
    try {
      var payload = JSON.parse(b64uDecode(parts[0]));
      if (payload.machine_id !== mid) {
        return { ok: false, error_code: "ERR-HW-MISMATCH", reason: "License is locked to another device.", machine_id: mid, purchase_url: PURCHASE_URL, support_email: SUPPORT_EMAIL };
      }
      return {
        ok: true,
        error_code: "",
        reason: "Activated on this phone.",
        machine_id: mid,
        licensee: payload.licensee || "Gumroad Customer",
        product_id: payload.product_id || "",
        purchase_url: PURCHASE_URL,
        support_email: SUPPORT_EMAIL
      };
    } catch (e) {
      return { ok: false, error_code: "ERR-LICENSE-FORMAT", reason: "Corrupted license receipt.", machine_id: mid, purchase_url: PURCHASE_URL, support_email: SUPPORT_EMAIL };
    }
  }

  function getStatus() {
    var saved = "";
    try { saved = localStorage.getItem(RECEIPT_KEY) || ""; } catch (e) {}
    return verifyReceipt(saved);
  }

  function postGumroad(productId, key, incrementUses, cb) {
    var xhr;
    try {
      xhr = new XMLHttpRequest({ mozSystem: true });
    } catch (e) {
      xhr = new XMLHttpRequest();
    }
    xhr.open("POST", GUMROAD_VERIFY_URL, true);
    xhr.timeout = 15000;
    xhr.setRequestHeader("Content-Type", "application/x-www-form-urlencoded");
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) return;
      if (xhr.status === 0) {
        cb({ success: false, _network: true, message: "Could not reach Gumroad. Check data or Wi-Fi." });
        return;
      }
      try {
        cb(JSON.parse(xhr.responseText || "{}"));
      } catch (e) {
        cb({ success: false, message: "Invalid response from Gumroad." });
      }
    };
    xhr.onerror = function () {
      cb({ success: false, _network: true, message: "Network error reaching Gumroad." });
    };
    var form = "product_id=" + encodeURIComponent(productId) +
      "&license_key=" + encodeURIComponent(key) +
      "&increment_uses_count=" + (incrementUses ? "true" : "false");
    xhr.send(form);
  }

  function activateKey(rawKey, onDone) {
    var key = (rawKey || "").trim();
    var mid = getMachineId();
    if (key.length < 8) {
      onDone({ ok: false, error_code: "ERR-INVALID-KEY", reason: "Enter a valid Gumroad license key.", machine_id: mid });
      return;
    }
    var products = configuredProducts();
    if (products.length === 0) {
      onDone({ ok: false, error_code: "ERR-PRODUCT-UNCONFIGURED", reason: "Gumroad Product ID is not configured in this build yet.", machine_id: mid });
      return;
    }

    var idx = 0;
    var lastReason = "License key was not recognized for AENEAS.";

    function tryNext() {
      if (idx >= products.length) {
        onDone({ ok: false, error_code: "ERR-GUMROAD-INVALID", reason: lastReason, machine_id: mid });
        return;
      }
      var item = products[idx++];
      postGumroad(item.product_id, key, false, function (probe) {
        if (!probe.success) {
          if (probe._network) {
            onDone({ ok: false, error_code: "ERR-GUMROAD-NETWORK", reason: probe.message, machine_id: mid });
            return;
          }
          if (probe.message) lastReason = probe.message;
          tryNext();
          return;
        }
        var purchase = probe.purchase || {};
        if (purchase.refunded || purchase.chargebacked || purchase.disputed) {
          onDone({ ok: false, error_code: "ERR-GUMROAD-REVOKED", reason: "This license was refunded or disputed.", machine_id: mid });
          return;
        }
        var uses = Number(probe.uses || 0);
        if (uses >= GUMROAD_MAX_USES) {
          onDone({ ok: false, error_code: "ERR-GUMROAD-USES-EXCEEDED", reason: "Max " + GUMROAD_MAX_USES + " device activations reached.", machine_id: mid });
          return;
        }
        postGumroad(item.product_id, key, true, function (commit) {
          if (!commit.success) {
            onDone({ ok: false, error_code: "ERR-GUMROAD-COMMIT", reason: commit.message || "Could not complete activation.", machine_id: mid });
            return;
          }
          var pObj = commit.purchase || purchase;
          var payload = {
            v: 1,
            app: "AENEAS",
            tier: item.tier,
            product_id: item.product_id,
            machine_id: mid,
            licensee: pObj.email || "Gumroad Customer",
            key_tail: key.slice(-8),
            uses: Number(commit.uses || (uses + 1)),
            activated_at: new Date().toISOString()
          };
          var payloadB64 = b64uEncode(JSON.stringify(payload));
          var receipt = RECEIPT_PREFIX + payloadB64 + "." + computeSeal(payloadB64, mid);
          try { localStorage.setItem(RECEIPT_KEY, receipt); } catch (e) {}
          onDone(verifyReceipt(receipt));
        });
      });
    }

    tryNext();
  }

  global.AeneasLicense = {
    GUMROAD_PRODUCT_IDS: GUMROAD_PRODUCT_IDS,
    PURCHASE_URL: PURCHASE_URL,
    SUPPORT_EMAIL: SUPPORT_EMAIL,
    getMachineId: getMachineId,
    getStatus: getStatus,
    activateKey: activateKey
  };
})(window);
