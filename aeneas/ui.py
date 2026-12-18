"""Flat Tomey General Crimson + Turquoise UI for AENEAS (Windows, macOS, Linux, ChromeOS)."""

from __future__ import annotations

_COVENANT_ANCHOR = "1 Corinthians 14:40 — Let all things be done decently and in order."


AENEAS_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AENEAS — Automated Email Navigation, Extraction And Sorting</title>
  <link rel="icon" href="/brand/aeneas.png" type="image/png" />
  <link rel="manifest" href="/manifest.webmanifest" />
  <meta name="theme-color" content="#d8001b" />
  <style>
    :root {
      --crimson: #d8001b;
      --crimson-btn: #c9031e;
      --crimson-hover: #ad0219;
      --teal: #00c2be;
      --white: #ffffff;
      --line: rgba(255, 255, 255, 0.35);
      --line-strong: rgba(255, 255, 255, 0.72);
      --radius: 9px;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0; min-height: 100%;
      background: var(--crimson); color: var(--white);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 15px; line-height: 1.45;
    }
    .page { max-width: 1440px; margin: 0 auto; padding: 14px 24px 36px; display: flex; flex-direction: column; gap: 14px; }
    .hidden { display: none !important; }

    /* Top Bar on Crimson */
    .topbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; padding: 4px 0; }
    .brand { display: flex; align-items: center; gap: 14px; border: 0; background: transparent; color: #fff; cursor: pointer; text-align: left; padding: 0; }
    .brand img { width: 96px; height: 96px; border-radius: 50%; background: #fff; padding: 4px; object-fit: contain; }
    .brand-name { font-size: 34px; font-weight: 800; line-height: 1; }
    .brand-sub { font-size: 14px; font-weight: 600; opacity: .9; margin-top: 3px; }
    .topnav { display: flex; flex-wrap: wrap; align-items: center; }
    .nav-item {
      border: 0; border-left: 1px solid var(--line); background: transparent; color: rgba(255,255,255,.88);
      padding: 10px 20px; font-size: 15px; font-weight: 700; cursor: pointer;
    }
    .nav-item:hover, .nav-item.active { color: #fff; }
    .nav-item.active { text-decoration: underline; text-underline-offset: 7px; text-decoration-thickness: 2px; }

    /* Flat Turquoise Cards */
    .card { background: var(--teal); border-radius: var(--radius); padding: 16px 20px; }
    .card-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
    .card-title { margin: 0; font-size: 19px; font-weight: 800; text-transform: uppercase; letter-spacing: .02em; }
    .big-num { font-size: 20px; font-weight: 800; }

    /* Buttons */
    .btn {
      border: 0; border-radius: 7px; padding: 10px 18px; font-size: 14px; font-weight: 800;
      cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      text-decoration: none;
    }
    .btn-red { background: var(--crimson-btn); color: #fff; }
    .btn-red:hover { background: var(--crimson-hover); }
    .btn-outline { background: transparent; color: #fff; border: 1px solid var(--line-strong); }
    .btn-outline:hover { background: rgba(255,255,255,.15); }
    .btn-sm { padding: 6px 12px; font-size: 13px; }
    .btn-block { width: 100%; }

    /* Notice */
    .banner { background: var(--teal); border: 2px solid #fff; border-radius: var(--radius); padding: 12px 16px; display: none; justify-content: space-between; align-items: center; font-weight: 700; }
    .banner.show { display: flex; }

    /* 4-Stage White Pill Progress Bar */
    .stages { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 14px 0; }
    .stage-btn { border: 0; background: transparent; color: #fff; cursor: pointer; padding: 0; text-align: center; }
    .stage-pill { height: 10px; border-radius: 999px; background: #fff; width: 100%; }
    .stage-pill.dim { background: rgba(255,255,255,.35); }
    .stage-lbl { font-size: 12px; font-weight: 600; margin-top: 6px; opacity: .95; }

    /* Framed Inner Box inside Turquoise */
    .inner-box { border: 1px solid var(--line-strong); border-radius: 8px; padding: 12px 14px; }
    .add-grid { display: grid; grid-template-columns: 1.2fr 2fr auto; gap: 10px; margin-top: 8px; }
    .more-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px; }
    input, select, textarea {
      width: 100%; padding: 9px 11px; border-radius: 6px; border: 0;
      background: #fff; color: #0f172a; font-size: 14px; font-weight: 600;
    }
    .starter-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 10px; }
    .chip { border: 1px solid var(--line-strong); background: transparent; color: #fff; border-radius: 6px; padding: 4px 10px; font-size: 12px; font-weight: 700; cursor: pointer; }
    .chip:hover { background: rgba(255,255,255,.15); }

    /* 50/50 Two-Column Split */
    .split { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: stretch; }
    .list { border-top: 1px solid var(--line); margin-top: 10px; }
    .row-item {
      width: 100%; border: 0; border-bottom: 1px solid var(--line); background: transparent; color: #fff;
      padding: 10px 6px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
      text-align: left; cursor: pointer;
    }
    .row-item:hover, .row-item.selected { background: rgba(255,255,255,.16); }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
    .dot-unread { background: var(--crimson); }
    .dot-read { background: rgba(255,255,255,.5); }
    .row-main { min-width: 0; flex: 1; }
    .row-title { font-weight: 800; font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .row-sub { font-size: 12px; opacity: .88; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    /* Recent Table Rows */
    .recent-row {
      width: 100%; border: 0; border-bottom: 1px solid var(--line); background: transparent; color: #fff;
      padding: 10px 4px; display: grid; grid-template-columns: 180px 150px 1fr 70px 80px; gap: 10px;
      align-items: center; text-align: left; cursor: pointer; font-size: 13px;
    }
    .recent-row:hover { background: rgba(255,255,255,.14); }

    /* 3-Step Guided Wizard */
    .wiz { max-width: 780px; margin: 0 auto; width: 100%; }
    .prov-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 14px 0; }
    .prov-btn {
      border: 2px solid var(--line-strong); background: rgba(255,255,255,.1); color: #fff;
      border-radius: 8px; padding: 14px; text-align: left; cursor: pointer;
    }
    .prov-btn.sel { background: var(--crimson-btn); border-color: #fff; }
    .prov-btn strong { display: block; font-size: 15px; }
    .prov-btn small { font-size: 12px; opacity: .9; }

    /* Modal */
    .modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,.62); display: none; align-items: center; justify-content: center; padding: 16px; z-index: 50; }
    .modal-bg.open { display: flex; }
    .modal { background: var(--teal); border: 2px solid #fff; border-radius: var(--radius); max-width: 680px; width: 100%; max-height: 85vh; display: flex; flex-direction: column; overflow: hidden; }
    .modal-head { background: var(--crimson); padding: 14px 18px; display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
    .modal-body { padding: 18px; overflow-y: auto; white-space: pre-wrap; font-size: 15px; line-height: 1.55; }

    @media (max-width: 960px) {
      .split, .add-grid, .more-grid, .prov-grid { grid-template-columns: 1fr; }
      .recent-row { grid-template-columns: 1fr; gap: 3px; }
      .stages { grid-template-columns: repeat(2, 1fr); }
    }
  </style>
</head>
<body>
  <div class="page">
    <header class="topbar">
      <button type="button" class="brand" id="btn-home">
        <img src="/brand/aeneas.png" alt="AENEAS" />
        <div>
          <div class="brand-name">AENEAS</div>
          <div class="brand-sub">Tomey General &bull; Automated Email Navigation, Extraction And Sorting</div>
        </div>
      </button>
      <nav class="topnav">
        <button type="button" class="nav-item active" data-tab="dashboard">Dashboard</button>
        <button type="button" class="nav-item" data-tab="connect">Connect Email</button>
        <button type="button" class="nav-item" data-tab="license">License</button>
        <button type="button" class="nav-item" data-tab="settings">Settings</button>
      </nav>
    </header>

    <div class="banner" id="banner">
      <span id="banner-text"></span>
      <button type="button" class="btn btn-red btn-sm" id="banner-close">OK</button>
    </div>

    <!-- DASHBOARD TAB -->
    <div id="tab-dashboard" style="display:flex; flex-direction:column; gap:14px;">
      <section class="card card-row">
        <div>
          <div style="font-size:20px; font-weight:800;" id="hero-status">Inbox ready</div>
          <div style="font-size:14px; opacity:.95; margin-top:2px;" id="hero-sub">Automated Email Navigation, Extraction And Sorting</div>
          <div style="font-size:12px; opacity:.85; margin-top:4px;" id="hero-sync">Not checked yet</div>
        </div>
        <div style="display:flex; gap:10px;">
          <button type="button" class="btn btn-outline" id="btn-open-wizard">Connect Email (3 Steps)</button>
          <button type="button" class="btn btn-red" id="btn-refresh">Check Mail</button>
        </div>
      </section>

      <section class="card">
        <div class="card-row">
          <div style="display:flex; align-items:center; gap:12px;">
            <h2 class="card-title">INBOX PIPELINE</h2>
            <span style="font-size:14px; font-weight:700;">&#9679; Auto-Sorting Active</span>
          </div>
          <div style="display:flex; align-items:center; gap:12px;">
            <span style="font-weight:700;" id="pipe-count">0/0 sorted</span>
            <button type="button" class="btn btn-red btn-sm" id="btn-refresh-2">Refresh</button>
          </div>
        </div>

        <div class="stages">
          <button type="button" class="stage-btn" id="st-1"><div class="stage-pill"></div><div class="stage-lbl">1. Pick Email</div></button>
          <button type="button" class="stage-btn" id="st-2"><div class="stage-pill"></div><div class="stage-lbl">2. App Password</div></button>
          <button type="button" class="stage-btn" id="st-3"><div class="stage-pill"></div><div class="stage-lbl">3. Sorting Rules</div></button>
          <button type="button" class="stage-btn" id="st-4"><div class="stage-pill"></div><div class="stage-lbl">4. Ready</div></button>
        </div>

        <div class="inner-box">
          <div class="card-row">
            <strong id="bar-title">Add a New Bucket</strong>
            <div style="display:flex; gap:10px;">
              <button type="button" class="btn btn-outline btn-sm" id="btn-toggle-more">More options</button>
              <button type="button" class="btn btn-outline btn-sm hidden" id="btn-cancel-edit">Cancel</button>
            </div>
          </div>
          <form id="rule-form">
            <div class="add-grid">
              <input type="text" id="r-name" placeholder="Bucket name (e.g. Bills &amp; Receipts)" />
              <input type="text" id="r-keywords" placeholder="Words to look for (e.g. invoice, receipt, bill)" />
              <button type="submit" class="btn btn-red" id="btn-save-rule">+ Add Bucket</button>
            </div>
            <div class="more-grid hidden" id="more-options">
              <input type="text" id="r-sender" placeholder="Only from sender (e.g. @amazon.com)" />
              <select id="r-mode">
                <option value="any">Match ANY word (easiest)</option>
                <option value="all">Must contain ALL words</option>
              </select>
              <input type="text" id="r-exclude" placeholder="Skip words (e.g. unsubscribe)" />
            </div>
          </form>
          <div class="starter-row">
            <span style="font-size:12px; font-weight:700;">1-Click Starters:</span>
            <button type="button" class="chip" data-tpl="bills">+ Bills &amp; Receipts</button>
            <button type="button" class="chip" data-tpl="packages">+ Packages &amp; Orders</button>
            <button type="button" class="chip" data-tpl="family">+ Family &amp; Friends</button>
            <button type="button" class="chip" data-tpl="work">+ Work &amp; Quotes</button>
          </div>
        </div>
      </section>

      <section class="split">
        <div class="card">
          <div class="card-row">
            <h2 class="card-title">KEYWORD BUCKETS</h2>
            <span class="big-num" id="bucket-count">0</span>
          </div>
          <div style="display:flex; gap:10px; margin-top:12px;">
            <button type="button" class="btn btn-red" style="flex:1;" id="btn-refresh-3">Refresh All Buckets</button>
            <button type="button" class="btn btn-outline" id="btn-unread-toggle">Unread Only</button>
          </div>
          <div class="list" id="bucket-list"></div>
        </div>

        <div class="card">
          <div class="card-row">
            <h2 class="card-title" id="active-bucket-title">BUCKET EMAILS</h2>
            <span class="big-num" id="active-bucket-count">0</span>
          </div>
          <div style="display:flex; gap:12px; align-items:flex-start; margin-top:12px;">
            <button type="button" class="btn btn-red btn-sm" id="btn-mark-bucket-read">Mark All<br/>Read</button>
            <div style="font-size:13px; opacity:.95;" id="active-bucket-desc">Click any bucket on the left to inspect its emails.</div>
          </div>
          <div class="list" id="active-bucket-msgs"></div>
        </div>
      </section>

      <section class="card">
        <div class="card-row">
          <h2 class="card-title">RECENT EMAILS</h2>
          <input type="search" id="search-box" placeholder="Search sender, subject, or words..." style="max-width:280px;" />
        </div>
        <div class="list" id="recent-list"></div>
      </section>
    </div>

    <!-- CONNECT EMAIL TAB (3-STEP GUIDED WIZARD) -->
    <section id="tab-connect" class="card wiz hidden">
      <h2 class="card-title" style="margin-bottom:6px;">CONNECT YOUR EMAIL IN 3 EASY STEPS</h2>
      <div class="stages" style="grid-template-columns:repeat(3,1fr);">
        <button type="button" class="stage-btn" id="wp-1"><div class="stage-pill" id="wpb-1"></div><div class="stage-lbl">1. Pick Email Company</div></button>
        <button type="button" class="stage-btn" id="wp-2"><div class="stage-pill dim" id="wpb-2"></div><div class="stage-lbl">2. Get 16-Letter Code</div></button>
        <button type="button" class="stage-btn" id="wp-3"><div class="stage-pill dim" id="wpb-3"></div><div class="stage-lbl">3. Paste &amp; Connect</div></button>
      </div>

      <div id="wiz-1">
        <h3 style="margin:6px 0;">Who is your email with?</h3>
        <div class="prov-grid" id="prov-grid"></div>
        <div class="card-row" style="margin-top:14px;">
          <button type="button" class="btn btn-outline" id="btn-skip-wiz">Look at Dashboard First</button>
          <button type="button" class="btn btn-red" id="btn-to-2">Next Step &rarr;</button>
        </div>
      </div>

      <div id="wiz-2" class="hidden">
        <h3 style="margin:6px 0;" id="s2-title">Get your 16-letter App Password</h3>
        <div class="inner-box" style="margin:12px 0;">
          <a id="s2-link" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-red btn-block hidden">Open App Passwords Page</a>
          <ol id="s2-steps" style="padding-left:20px; margin:12px 0; line-height:1.55;"></ol>
          <div id="s2-note" style="font-size:13px; opacity:.92; padding-top:8px; border-top:1px solid var(--line);"></div>
        </div>
        <div class="card-row">
          <button type="button" class="btn btn-outline" id="btn-back-1">&larr; Back</button>
          <button type="button" class="btn btn-red" id="btn-to-3">I Have My Code &rarr;</button>
        </div>
      </div>

      <div id="wiz-3" class="hidden">
        <h3 style="margin:6px 0;">Paste your email &amp; 16-letter code</h3>
        <div style="margin:12px 0;">
          <label style="display:block; font-weight:800; margin-bottom:5px;">Your Email Address</label>
          <input type="email" id="inp-email" placeholder="you@gmail.com" />
        </div>
        <div style="margin:12px 0;">
          <label style="display:block; font-weight:800; margin-bottom:5px;">Your 16-Letter App Password</label>
          <input type="password" id="inp-pass" placeholder="Paste code here (spaces don't matter)" autocomplete="off" />
        </div>
        <details class="inner-box" id="adv-srv" style="margin:12px 0;">
          <summary style="cursor:pointer; font-weight:700; font-size:13px;">Advanced server settings (automatically pre-filled)</summary>
          <div class="more-grid">
            <input type="text" id="inp-host" placeholder="IMAP Server" />
            <input type="number" id="inp-port" value="993" />
            <input type="text" id="inp-folder" value="INBOX" />
          </div>
        </details>
        <div class="card-row">
          <button type="button" class="btn btn-outline" id="btn-back-2">&larr; Back</button>
          <button type="button" class="btn btn-red" id="btn-connect-now">Connect &amp; Check Mail</button>
        </div>
      </div>
    </section>

    <!-- LICENSE & HARDWARE BINDING TAB (Also shown automatically as Lock Screen when unactivated) -->
    <section id="tab-license" class="card wiz hidden">
      <div class="card-row" style="margin-bottom:8px;">
        <h2 class="card-title" id="lic-heading">AENEAS LICENSE &amp; HARDWARE LOCK</h2>
        <span style="font-weight:800; font-size:13px;" id="lic-badge">LOCKED</span>
      </div>
      <p style="margin:0 0 12px; font-size:14px; opacity:.95;" id="lic-reason">Activate AENEAS with your Gumroad license key (verified once online, then hardware-bound to run offline forever).</p>

      <div class="inner-box" style="margin-bottom:14px;">
        <div style="font-size:12px; font-weight:700; opacity:.9;">THIS COMPUTER&rsquo;S HARDWARE FINGERPRINT (MACHINE ID)</div>
        <div class="card-row" style="margin-top:6px;">
          <code style="font-size:18px; font-weight:800; letter-spacing:.04em; user-select:all;" id="lic-mid">AEN-HW-...</code>
          <span style="font-size:12px; font-weight:700;" id="lic-seal">Integrity Seal: Verified</span>
        </div>
        <div style="font-size:13px; margin-top:8px; opacity:.92;" id="lic-owner"></div>
      </div>

      <div class="inner-box" style="margin-bottom:14px;">
        <label style="display:block; font-weight:800; margin-bottom:6px;">Paste Gumroad License Key (or offline AEN1 key)</label>
        <input type="text" id="inp-lic-key" placeholder="XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX or AEN1..." autocomplete="off" spellcheck="false" />
        <div class="card-row" style="margin-top:10px;">
          <a id="lic-buy-link" href="https://tomeygeneral.gumroad.com" target="_blank" rel="noopener noreferrer" class="btn btn-outline">Purchase Official License</a>
          <button type="button" class="btn btn-red" id="btn-activate-lic">Verify &amp; Activate License</button>
        </div>
      </div>

      <div style="font-size:12px; opacity:.9;">
        Need a hardware transfer or help? Email <strong id="lic-support">tomeygeneral@gmail.com</strong> with your Machine ID above.
      </div>
    </section>

    <!-- SETTINGS TAB (rules.json) -->
    <section id="tab-settings" class="card wiz hidden">
      <div class="card-row" style="margin-bottom:12px;">
        <h2 class="card-title">SETTINGS &amp; RULES.JSON</h2>
        <button type="button" class="btn btn-red btn-sm" id="btn-save-json">Apply Rules</button>
      </div>
      <textarea id="json-editor" rows="16" style="font-family:monospace; font-size:12px;"></textarea>
    </section>
  </div>

  <!-- Safe Plain-Text Reader Modal -->
  <div class="modal-bg" id="reader-modal">
    <div class="modal">
      <div class="modal-head">
        <div>
          <strong style="font-size:17px;" id="rd-subj"></strong>
          <div style="font-size:12px; opacity:.9; margin-top:3px;" id="rd-meta"></div>
        </div>
        <div style="display:flex; gap:8px;">
          <button type="button" class="btn btn-outline btn-sm" id="rd-toggle">Mark Unread</button>
          <button type="button" class="btn btn-outline btn-sm" id="rd-close">Close</button>
        </div>
      </div>
      <div class="modal-body" id="rd-body"></div>
    </div>
  </div>

  <script>
  (() => {
    const STARTERS = {
      bills: { name: "Bills & Receipts", keywords: ["invoice", "receipt", "bill", "payment", "statement"], match_mode: "any", color: "teal" },
      packages: { name: "Packages & Orders", keywords: ["shipped", "tracking", "delivery", "order"], match_mode: "any", color: "amber" },
      family: { name: "Family & Friends", keywords: ["dinner", "weekend", "birthday", "photos", "visit"], match_mode: "any", color: "crimson" },
      work: { name: "Work & Quotes", keywords: ["quote", "estimate", "urgent", "meeting", "schedule"], match_mode: "any", color: "slate" }
    };

    const $ = (id) => document.getElementById(id);
    let state = null;
    let activeTab = "dashboard";
    let wizStep = 1;
    let selectedProvider = "gmail";
    let selectedBucketId = null;
    let editingRuleId = null;
    let unreadOnly = false;
    let openMsg = null;
    let autoWizDone = false;

    function showBanner(msg) {
      $("banner-text").textContent = msg;
      $("banner").classList.add("show");
    }

    async function api(url, opts = {}) {
      const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || ("Error " + res.status));
      return data;
    }

    function setTab(tab) {
      activeTab = tab;
      if (state?.license && !state.license.ok && tab !== "license") { tab = "license"; }
      ["dashboard", "connect", "license", "settings"].forEach((t) => {
        $("tab-" + t).classList.toggle("hidden", t !== tab);
      });
      document.querySelectorAll(".nav-item").forEach((b) => {
        b.classList.toggle("active", b.dataset.tab === tab);
      });
    }

    function setWizStep(n) {
      wizStep = n;
      [1, 2, 3].forEach((i) => {
        $("wiz-" + i).classList.toggle("hidden", i !== n);
        $("wpb-" + i).className = "stage-pill" + (n >= i ? "" : " dim");
      });
      renderPresetGuide();
    }

    function getPreset(id) {
      return (state?.presets || []).find((p) => p.id === id) || state?.presets?.[0];
    }

    function renderProviders() {
      const g = $("prov-grid"); g.textContent = "";
      (state.presets || []).forEach((p) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "prov-btn" + (p.id === selectedProvider ? " sel" : "");
        const st = document.createElement("strong"); st.textContent = p.label;
        const sm = document.createElement("small"); sm.textContent = p.username_hint;
        b.appendChild(st); b.appendChild(sm);
        b.onclick = () => {
          selectedProvider = p.id;
          $("inp-host").value = p.imap_host || "";
          $("inp-port").value = p.imap_port || 993;
          $("inp-folder").value = p.default_folder || "INBOX";
          if (p.id === "custom") $("adv-srv").open = true;
          renderProviders();
          setWizStep(2);
        };
        g.appendChild(b);
      });
    }

    function renderPresetGuide() {
      const p = getPreset(selectedProvider);
      if (!p) return;
      $("s2-title").textContent = "Get your " + p.label + " 16-letter App Password";
      const link = $("s2-link");
      if (p.app_password_url && p.app_password_url.startsWith("https://")) {
        link.href = p.app_password_url;
        link.textContent = p.app_password_label || "Open App Passwords Page";
        link.classList.remove("hidden");
      } else {
        link.classList.add("hidden");
      }
      const ol = $("s2-steps"); ol.textContent = "";
      (p.steps || []).forEach((s) => { const li = document.createElement("li"); li.textContent = s; ol.appendChild(li); });
      $("s2-note").textContent = p.notes || "";
      $("inp-email").placeholder = p.username_hint || "you@example.com";
    }

    function startEditRule(rule) {
      editingRuleId = rule.id;
      $("bar-title").textContent = 'Editing Bucket: ' + rule.name;
      $("r-name").value = rule.name || "";
      $("r-keywords").value = (rule.keywords || []).join(", ");
      $("r-sender").value = rule.sender_filter || "";
      $("r-mode").value = rule.match_mode || "any";
      $("r-exclude").value = (rule.exclude_keywords || []).join(", ");
      $("btn-save-rule").textContent = "Save";
      $("btn-cancel-edit").classList.remove("hidden");
      if (rule.sender_filter || rule.match_mode === "all" || (rule.exclude_keywords || []).length) {
        $("more-options").classList.remove("hidden");
      }
      setTab("dashboard");
    }

    function resetRuleForm() {
      editingRuleId = null;
      $("bar-title").textContent = "Add a New Bucket";
      $("r-name").value = ""; $("r-keywords").value = ""; $("r-sender").value = "";
      $("r-mode").value = "any"; $("r-exclude").value = "";
      $("btn-save-rule").textContent = "+ Add Bucket";
      $("btn-cancel-edit").classList.add("hidden");
    }

    async function openMessage(id) {
      const msg = await api("/api/messages/" + id);
      openMsg = msg;
      $("rd-subj").textContent = msg.subject || "(No subject)";
      $("rd-meta").textContent = (msg.sender_name || msg.sender_email) + " • " + (msg.received_at || "");
      $("rd-body").textContent = msg.body_text || msg.snippet || "";
      $("rd-toggle").textContent = "Mark Unread";
      $("reader-modal").classList.add("open");
      if (!msg.is_read) {
        await api("/api/messages/" + id + "/read", { method: "POST", body: JSON.stringify({ is_read: true }) });
        openMsg.is_read = true;
        await refreshState();
      }
    }

    function renderDashboard() {
      const s = state.settings || {};
      const dash = state.dashboard || {};
      const buckets = dash.buckets || [];
      const unmatched = dash.unmatched || [];
      const totalUnread = dash.total_unread || 0;
      const totalMsgs = dash.total_messages || 0;
      const sorted = Math.max(0, totalMsgs - unmatched.length);

      $("hero-status").textContent = (s.imap_user || s.imap_username)
        ? ((s.imap_user || s.imap_username) + " — " + totalUnread + " unread email" + (totalUnread === 1 ? "" : "s"))
        : ("AENEAS ready — " + totalUnread + " unread across " + buckets.length + " buckets");
      $("hero-sync").textContent = state.sync_state?.last_sync_at
        ? ("Last checked: " + state.sync_state.last_sync_at)
        : "Not checked yet — tap Check Mail or Connect Email";
      $("pipe-count").textContent = sorted + "/" + totalMsgs + " sorted";
      $("bucket-count").textContent = String(buckets.length);

      if (!selectedBucketId || (selectedBucketId !== "unmatched" && !buckets.some((b) => b.rule.id === selectedBucketId))) {
        selectedBucketId = buckets[0]?.rule?.id || "unmatched";
      }

      // Left Card: Buckets list
      const bl = $("bucket-list"); bl.textContent = "";
      buckets.forEach((b) => {
        const row = document.createElement("div");
        row.className = "row-item" + (selectedBucketId === b.rule.id ? " selected" : "");
        row.onclick = () => { selectedBucketId = b.rule.id; renderDashboard(); };
        const main = document.createElement("div"); main.className = "row-main";
        const t = document.createElement("div"); t.className = "row-title"; t.textContent = b.rule.name;
        const sub = document.createElement("div"); sub.className = "row-sub"; sub.textContent = (b.rule.keywords || []).join(", ");
        main.appendChild(t); main.appendChild(sub);

        const right = document.createElement("div");
        right.style.display = "flex"; right.style.gap = "8px"; right.style.alignItems = "center";
        const cnt = document.createElement("span");
        cnt.style.fontWeight = "800"; cnt.style.fontSize = "13px";
        cnt.textContent = b.unread_count > 0 ? (b.unread_count + " unread") : (b.total_count + " read");
        const eb = document.createElement("button"); eb.type = "button"; eb.className = "btn btn-outline btn-sm"; eb.textContent = "Edit";
        eb.onclick = (e) => { e.stopPropagation(); startEditRule(b.rule); };
        const db = document.createElement("button"); db.type = "button"; db.className = "btn btn-outline btn-sm"; db.textContent = "Del";
        db.onclick = async (e) => { e.stopPropagation(); await api("/api/rules/" + encodeURIComponent(b.rule.id), { method: "DELETE" }); await refreshState(); };
        right.appendChild(cnt); right.appendChild(eb); right.appendChild(db);
        row.appendChild(main); row.appendChild(right);
        bl.appendChild(row);
      });

      const uRow = document.createElement("div");
      uRow.className = "row-item" + (selectedBucketId === "unmatched" ? " selected" : "");
      uRow.onclick = () => { selectedBucketId = "unmatched"; renderDashboard(); };
      const um = document.createElement("div"); um.className = "row-main";
      const ut = document.createElement("div"); ut.className = "row-title"; ut.textContent = "Everything Else";
      const us = document.createElement("div"); us.className = "row-sub"; us.textContent = "Emails not matched by any bucket";
      um.appendChild(ut); um.appendChild(us);
      const uc = document.createElement("span"); uc.style.fontWeight = "800"; uc.textContent = unmatched.length + " total";
      uRow.appendChild(um); uRow.appendChild(uc);
      bl.appendChild(uRow);

      // Right Card: Selected Bucket Emails
      const activeB = buckets.find((b) => b.rule.id === selectedBucketId);
      const activeMsgs = activeB ? (activeB.messages || []) : unmatched;
      $("active-bucket-title").textContent = activeB ? activeB.rule.name : "EVERYTHING ELSE";
      $("active-bucket-count").textContent = String(activeMsgs.length);
      $("active-bucket-desc").textContent = activeB
        ? ("Matching " + activeB.rule.match_mode.toUpperCase() + ": " + (activeB.rule.keywords || []).join(", "))
        : "Emails that did not match any active bucket yet.";

      const ml = $("active-bucket-msgs"); ml.textContent = "";
      if (activeMsgs.length === 0) {
        const emp = document.createElement("div");
        emp.style.padding = "22px 6px"; emp.style.opacity = ".85"; emp.textContent = "No emails in this bucket right now.";
        ml.appendChild(emp);
      } else {
        activeMsgs.forEach((m, idx) => {
          const btn = document.createElement("button");
          btn.type = "button"; btn.className = "row-item";
          btn.onclick = () => openMessage(m.id);
          const left = document.createElement("div");
          left.style.display = "flex"; left.style.alignItems = "center"; left.style.gap = "10px"; left.style.minWidth = "0"; left.style.flex = "1";
          const num = document.createElement("span"); num.style.fontWeight = "700"; num.style.opacity = ".8"; num.textContent = String(idx + 1);
          const dot = document.createElement("span"); dot.className = "dot " + (m.is_read ? "dot-read" : "dot-unread");
          const rm = document.createElement("div"); rm.className = "row-main";
          const rt = document.createElement("div"); rt.className = "row-title"; rt.textContent = m.subject || "(No subject)";
          const rs = document.createElement("div"); rs.className = "row-sub"; rs.textContent = m.sender_name || m.sender_email || "";
          rm.appendChild(rt); rm.appendChild(rs);
          left.appendChild(num); left.appendChild(dot); left.appendChild(rm);
          const dt = document.createElement("span"); dt.style.fontWeight = "800"; dt.style.fontSize = "12px"; dt.textContent = m.received_at || "";
          btn.appendChild(left); btn.appendChild(dt);
          ml.appendChild(btn);
        });
      }

      // Bottom Card: Recent Emails (deduplicated across buckets + unmatched)
      const seen = new Set();
      const recent = [];
      buckets.forEach((b) => (b.messages || []).forEach((m) => { if (!seen.has(m.id)) { seen.add(m.id); recent.push({ m, b: b.rule.name }); } }));
      unmatched.forEach((m) => { if (!seen.has(m.id)) { seen.add(m.id); recent.push({ m, b: "Everything Else" }); } });

      const rl = $("recent-list"); rl.textContent = "";
      if (recent.length === 0) {
        const emp = document.createElement("div"); emp.style.padding = "18px 4px"; emp.textContent = "No emails fetched yet. Connect your email and click Check Mail.";
        rl.appendChild(emp);
      } else {
        recent.slice(0, 40).forEach(({ m, b }) => {
          const btn = document.createElement("button");
          btn.type = "button"; btn.className = "recent-row";
          btn.onclick = () => openMessage(m.id);
          const c1 = document.createElement("div"); c1.style.display = "flex"; c1.style.alignItems = "center"; c1.style.gap = "8px"; c1.style.fontWeight = "800";
          const dot = document.createElement("span"); dot.className = "dot " + (m.is_read ? "dot-read" : "dot-unread");
          const sn = document.createElement("span"); sn.textContent = m.sender_name || m.sender_email || "";
          c1.appendChild(dot); c1.appendChild(sn);
          const c2 = document.createElement("div"); c2.textContent = b;
          const c3 = document.createElement("div"); c3.textContent = (m.subject || "(No subject)") + " — " + (m.snippet || "");
          const c4 = document.createElement("div"); c4.textContent = m.is_read ? "read" : "unread";
          const c5 = document.createElement("div"); c5.textContent = m.received_at || "";
          btn.appendChild(c1); btn.appendChild(c2); btn.appendChild(c3); btn.appendChild(c4); btn.appendChild(c5);
          rl.appendChild(btn);
        });
      }
    }

    async function refreshState() {
      const q = encodeURIComponent($("search-box").value.trim());
      state = await api("/api/state?q=" + q + "&unread=" + (unreadOnly ? "1" : "0"));
      const s = state.settings || {};
      selectedProvider = s.provider || "gmail";
      $("inp-email").value = s.imap_user || (s.imap_user || s.imap_username) || "";
      const lic = state.license || {};
      $("lic-mid").textContent = lic.machine_id || "AEN-HW-UNKNOWN";
      $("lic-badge").textContent = lic.ok ? "ACTIVE & HARDWARE-LOCKED" : ("LOCKED (" + (lic.code || "ERR-NO-LICENSE") + ")");
      $("lic-reason").textContent = lic.reason || "";
      $("lic-seal").textContent = lic.covenant_ok ? ("Integrity Seal: Verified (" + (lic.covenant_digest || "") + "...)") : "INTEGRITY SEAL BROKEN";
      $("lic-buy-link").href = (lic.purchase_url && lic.purchase_url.startsWith("https://")) ? lic.purchase_url : "https://tomeygeneral.gumroad.com";
      $("lic-support").textContent = lic.support_email || "tomeygeneral@gmail.com";
      const lp = lic.license || {};
      $("lic-owner").textContent = lic.ok && lp.licensee ? ("Licensed to: " + lp.licensee + (lp.order_id ? (" • Order #" + lp.order_id) : "")) : "";
      $("inp-host").value = s.imap_host || (getPreset(selectedProvider)?.imap_host || "");
      $("inp-port").value = s.imap_port || 993;
      $("inp-folder").value = s.imap_folder || "INBOX";
      $("json-editor").value = JSON.stringify({ schema_version: 1, rules: state.rules || [] }, null, 2);

      renderProviders();
      renderPresetGuide();
      renderDashboard();

      if (state.license && !state.license.ok) {
        setTab("license");
        return;
      }
      if (!autoWizDone && (!(s.imap_user || (s.imap_user || s.imap_username)) || !s.has_password)) {
        autoWizDone = true;
        setTab("connect");
        setWizStep(1);
      }
    }

    async function doSync() {
      try {
        const res = await api("/api/sync", { method: "POST", body: "{}" });
        await refreshState();
        showBanner(res.ok ? ("Inbox checked! " + (res.imported || 0) + " new emails pulled in.") : (res.error || "Connect your email first."));
      } catch (err) {
        showBanner(err.message);
      }
    }

    document.querySelectorAll(".nav-item").forEach((b) => b.addEventListener("click", () => {
      setTab(b.dataset.tab);
      if (b.dataset.tab === "connect") setWizStep(1);
    }));
    $("btn-home").onclick = () => setTab("dashboard");
    $("btn-open-wizard").onclick = () => { setTab("connect"); setWizStep(1); };
    $("btn-skip-wiz").onclick = () => setTab("dashboard");
    $("btn-to-2").onclick = () => setWizStep(2);
    $("btn-back-1").onclick = () => setWizStep(1);
    $("btn-to-3").onclick = () => setWizStep(3);
    $("btn-back-2").onclick = () => setWizStep(2);
    $("wp-1").onclick = () => setWizStep(1);
    $("wp-2").onclick = () => setWizStep(2);
    $("wp-3").onclick = () => setWizStep(3);
    $("st-1").onclick = () => { setTab("connect"); setWizStep(1); };
    $("st-2").onclick = () => { setTab("connect"); setWizStep(2); };
    $("banner-close").onclick = () => $("banner").classList.remove("show");
    $("btn-toggle-more").onclick = () => $("more-options").classList.toggle("hidden");
    $("btn-cancel-edit").onclick = resetRuleForm;
    $("btn-refresh").onclick = doSync;
    $("btn-refresh-2").onclick = doSync;
    $("btn-refresh-3").onclick = doSync;
    $("btn-unread-toggle").onclick = async () => { unreadOnly = !unreadOnly; $("btn-unread-toggle").textContent = unreadOnly ? "Show All" : "Unread Only"; await refreshState(); };
    $("btn-mark-bucket-read").onclick = async () => {
      if (!selectedBucketId || selectedBucketId === "unmatched") return;
      await api("/api/buckets/" + encodeURIComponent(selectedBucketId) + "/read", { method: "POST", body: "{}" });
      await refreshState();
      showBanner("Marked bucket as read.");
    };

    let sTimer = null;
    $("search-box").addEventListener("input", () => { clearTimeout(sTimer); sTimer = setTimeout(refreshState, 180); });

    $("rule-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const payload = {
          name: $("r-name").value.trim(),
          keywords: $("r-keywords").value,
          sender_filter: $("r-sender").value.trim(),
          match_mode: $("r-mode").value,
          exclude_keywords: $("r-exclude").value,
        };
        if (editingRuleId) {
          await api("/api/rules/" + encodeURIComponent(editingRuleId), { method: "PUT", body: JSON.stringify(payload) });
          showBanner('Updated "' + payload.name + '".');
        } else {
          await api("/api/rules", { method: "POST", body: JSON.stringify(payload) });
          showBanner('Added "' + payload.name + '" bucket!');
        }
        resetRuleForm();
        await refreshState();
      } catch (err) { showBanner(err.message); }
    });

    document.querySelectorAll(".chip").forEach((c) => c.addEventListener("click", async () => {
      const tpl = STARTERS[c.dataset.tpl];
      if (!tpl) return;
      await api("/api/rules", { method: "POST", body: JSON.stringify(tpl) });
      await refreshState();
      showBanner('Added "' + tpl.name + '" bucket!');
    }));

    $("btn-connect-now").onclick = async () => {
      try {
        const payload = {
          provider: selectedProvider,
          imap_host: $("inp-host").value.trim(),
          imap_port: Number($("inp-port").value) || 993,
          imap_folder: $("inp-folder").value.trim() || "INBOX",
          imap_user: $("inp-email").value.trim(),
          app_password: $("inp-pass").value.trim(),
        };
        await api("/api/settings", { method: "POST", body: JSON.stringify(payload) });
        const test = await api("/api/settings/test", { method: "POST", body: JSON.stringify(payload) });
        if (!test.ok) { showBanner(test.error || "Sign-in failed."); return; }
        $("inp-pass").value = "";
        await api("/api/sync", { method: "POST", body: "{}" });
        await refreshState();
        setTab("dashboard");
        showBanner("Connected! Your emails are sorted into buckets.");
      } catch (err) { showBanner(err.message); }
    };

    $("btn-save-json").onclick = async () => {
      try {
        const parsed = JSON.parse($("json-editor").value);
        const list = Array.isArray(parsed) ? parsed : parsed.rules;
        await api("/api/rules/bulk", { method: "PUT", body: JSON.stringify({ rules: list }) });
        await refreshState();
        showBanner("Saved rules.json!");
      } catch (err) { showBanner("JSON error: " + err.message); }
    };

    $("rd-close").onclick = () => $("reader-modal").classList.remove("open");
    $("rd-toggle").onclick = async () => {
      if (!openMsg) return;
      const next = !openMsg.is_read;
      await api("/api/messages/" + openMsg.id + "/read", { method: "POST", body: JSON.stringify({ is_read: next }) });
      openMsg.is_read = next;
      $("rd-toggle").textContent = next ? "Mark Unread" : "Mark Read";
      await refreshState();
    };

    $("btn-activate-lic").onclick = async () => {
      try {
        const res = await api("/api/license/activate", { method: "POST", body: JSON.stringify({ license_key: $("inp-lic-key").value.trim() }) });
        $("inp-lic-key").value = "";
        await refreshState();
        setTab("dashboard");
        showBanner(res.reason || "License activated!");
      } catch (err) { showBanner(err.message); }
    };

    refreshState().catch((e) => showBanner(e.message));
  })();
  </script>
<script>if('serviceWorker' in navigator && (location.hostname==='127.0.0.1'||location.hostname==='localhost')){navigator.serviceWorker.register('/sw.js').catch(()=>{});}</script>
</body>
</html>
"""
