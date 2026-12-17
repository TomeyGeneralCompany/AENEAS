/* AENEAS KaiOS Presets & Custom Rule Engine (ES6-safe for KaiOS 2.5 & 3.0) */
(function (global) {
  "use strict";

  var PRESETS = [
    {
      id: "gmail",
      label: "Gmail",
      host: "imap.gmail.com",
      port: 993,
      hint: "you@gmail.com",
      url: "https://myaccount.google.com/apppasswords",
      steps: "1. Open myaccount.google.com/apppasswords on a computer or browser.\n2. Name it AENEAS and click Create.\n3. Type the 16-letter code here."
    },
    {
      id: "yahoo",
      label: "Yahoo Mail",
      host: "imap.mail.yahoo.com",
      port: 993,
      hint: "you@yahoo.com",
      url: "https://login.yahoo.com/myaccount/security/app-password",
      steps: "1. Open Yahoo Account Security.\n2. Click Generate App Password and name it AENEAS.\n3. Type the 16-letter code here."
    },
    {
      id: "outlook",
      label: "Outlook / Hotmail",
      host: "outlook.office365.com",
      port: 993,
      hint: "you@outlook.com",
      url: "https://account.live.com/proofs/manage/additional",
      steps: "1. Open Microsoft Additional Security Options.\n2. Turn on 2-step verification and create an App Password.\n3. Type that code here."
    },
    {
      id: "gmx",
      label: "GMX Mail",
      host: "imap.gmx.com",
      port: 993,
      hint: "you@gmx.com",
      url: "https://support.gmx.com/pop-imap/imap/index.html",
      steps: "1. Enable POP3 & IMAP in GMX Webmail Settings.\n2. Enter your full GMX email and password (or app password) here."
    },
    {
      id: "icloud",
      label: "iCloud Mail",
      host: "imap.mail.me.com",
      port: 993,
      hint: "you@icloud.com",
      url: "https://account.apple.com/account/manage",
      steps: "1. Open account.apple.com -> App-Specific Passwords.\n2. Generate a code named AENEAS.\n3. Enter that code here."
    },
    {
      id: "custom",
      label: "Other IMAP",
      host: "",
      port: 993,
      hint: "you@domain.com",
      url: "",
      steps: "Enter your provider's IMAP server, email address, and password."
    }
  ];

  var DEFAULT_RULES = [
    { id: "urgent", name: "Urgent & Quotes", keywords: ["quote", "estimate", "urgent", "asap"], match_mode: "any", sender_filter: "", exclude_keywords: ["unsubscribe"], color: "crimson", enabled: true },
    { id: "bills", name: "Bills & Receipts", keywords: ["invoice", "receipt", "bill", "payment"], match_mode: "any", sender_filter: "", exclude_keywords: [], color: "teal", enabled: true },
    { id: "packages", name: "Packages & Orders", keywords: ["shipped", "tracking", "delivery", "order"], match_mode: "any", sender_filter: "", exclude_keywords: [], color: "amber", enabled: true },
    { id: "family", name: "Family & Friends", keywords: ["dinner", "weekend", "birthday", "visit"], match_mode: "any", sender_filter: "", exclude_keywords: [], color: "slate", enabled: true }
  ];

  function cleanTerms(raw) {
    var arr = Array.isArray(raw) ? raw : String(raw || "").split(/[,\n;]+/);
    var seen = {};
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      var t = String(arr[i] || "").trim().replace(/\s+/g, " ").slice(0, 80);
      if (t && !seen[t.toLowerCase()]) {
        seen[t.toLowerCase()] = true;
        out.push(t);
      }
    }
    return out;
  }

  function matchRule(msg, rule) {
    if (!rule || rule.enabled === false) return false;
    var hay = (String(msg.subject || "") + "\n" + String(msg.body_text || msg.snippet || "")).toLowerCase();
    var sender = (String(msg.sender_name || "") + " <" + String(msg.sender_email || "") + ">").toLowerCase();

    if (rule.sender_filter) {
      var sf = cleanTerms(rule.sender_filter);
      var sOk = false;
      for (var s = 0; s < sf.length; s++) {
        if (sender.indexOf(sf[s].toLowerCase()) !== -1) { sOk = true; break; }
      }
      if (!sOk) return false;
    }

    var excl = cleanTerms(rule.exclude_keywords || []);
    for (var e = 0; e < excl.length; e++) {
      if (hay.indexOf(excl[e].toLowerCase()) !== -1) return false;
    }

    var kws = cleanTerms(rule.keywords || []);
    if (kws.length === 0) return Boolean(rule.sender_filter);

    var hits = 0;
    for (var k = 0; k < kws.length; k++) {
      if (hay.indexOf(kws[k].toLowerCase()) !== -1) hits++;
    }
    return rule.match_mode === "all" ? hits === kws.length : hits > 0;
  }

  global.AeneasEngine = {
    PRESETS: PRESETS,
    DEFAULT_RULES: DEFAULT_RULES,
    cleanTerms: cleanTerms,
    matchRule: matchRule
  };
})(window);
