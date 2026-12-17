"""Ultra-simple, grandmother-and-10-year-old-friendly bucketized dashboard UI for AENEAS."""

from __future__ import annotations

AENEAS_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AENEAS — Automated Email Navigation, Extraction And Sorting</title>
  <link rel="icon" href="/brand/aeneas.png" type="image/png" />
  <style>
    :root {
      --bg: #f6f8fa;
      --surface: #ffffff;
      --border: #dfe5ec;
      --text: #0f172a;
      --muted: #475569;
      --crimson: #c9031e;
      --crimson-dark: #a40218;
      --teal: #00beb6;
      --teal-dark: #009c95;
      --aqua: #00c4bf;
      --amber: #d97706;
      --slate: #334155;
      --radius: 12px;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0; height: 100%;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg); color: var(--text); font-size: 15px; line-height: 1.45;
    }
    .shell { display: flex; min-height: 100vh; }

    /* Left AENEAS Control Sidebar */
    .sidebar {
      width: 244px; flex: 0 0 244px; background: var(--surface);
      border-right: 1px solid var(--border); padding: 14px;
      display: flex; flex-direction: column; justify-content: space-between;
      position: sticky; top: 0; height: 100vh;
    }
    .brand-card {
      background: var(--crimson); border: 3px solid var(--aqua);
      border-radius: 10px; padding: 12px; color: #fff;
    }
    .brand-row { display: flex; align-items: center; gap: 10px; }
    .brand-card img {
      width: 42px; height: 42px; background: #fff; border-radius: 8px;
      padding: 4px; object-fit: contain;
    }
    .brand-sub { font-size: 11px; text-transform: uppercase; letter-spacing: .06em; opacity: .9; font-weight: 700; }
    .brand-title { font-size: 18px; font-weight: 800; line-height: 1.15; }
    .brand-meta {
      margin-top: 10px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,.25);
      display: flex; justify-content: space-between; font-size: 12px; font-weight: 600;
    }
    .nav { margin-top: 14px; display: flex; flex-direction: column; gap: 8px; }
    .nav-btn {
      width: 100%; border: 1px solid var(--border); background: #f8fafc; color: var(--text);
      border-radius: 9px; padding: 11px 12px; font-size: 15px; font-weight: 700;
      text-align: left; cursor: pointer; display: flex; align-items: center; justify-content: space-between;
    }
    .nav-btn:hover { background: #eef2f6; }
    .nav-btn.active { background: var(--teal); border-color: var(--teal); color: #fff; }
    .badge {
      display: inline-block; padding: 2px 8px; border-radius: 999px;
      font-size: 12px; font-weight: 800; background: var(--crimson); color: #fff;
    }
    .sidebar-section { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--border); }
    .sidebar-label { font-size: 11px; font-weight: 800; text-transform: uppercase; color: var(--muted); letter-spacing: .05em; margin-bottom: 8px; }
    .mini-list { display: flex; flex-direction: column; gap: 4px; max-height: 210px; overflow-y: auto; }
    .mini-item {
      border: 0; background: transparent; padding: 6px 8px; border-radius: 7px;
      display: flex; align-items: center; justify-content: space-between; cursor: pointer;
      font-size: 13px; font-weight: 600; color: var(--text); text-align: left;
    }
    .mini-item:hover { background: #f1f5f9; }
    .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; margin-right: 7px; flex-shrink: 0; }
    .dot-teal { background: var(--teal); } .dot-crimson { background: var(--crimson); }
    .dot-amber { background: var(--amber); } .dot-slate { background: var(--slate); }

    .btn {
      border: 0; border-radius: 9px; padding: 11px 16px; font-size: 15px; font-weight: 800;
      cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      text-decoration: none;
    }
    .btn-teal { background: var(--teal); color: #fff; }
    .btn-teal:hover { background: var(--teal-dark); }
    .btn-crimson { background: var(--crimson); color: #fff; }
    .btn-crimson:hover { background: var(--crimson-dark); }
    .btn-ghost { background: #fff; color: var(--text); border: 1px solid var(--border); }
    .btn-ghost:hover { background: #f1f5f9; }
    .btn-sm { padding: 7px 11px; font-size: 13px; border-radius: 7px; }
    .btn-block { width: 100%; }

    /* Main Area */
    .main { flex: 1; min-width: 0; display: flex; flex-direction: column; }
    .topbar {
      background: var(--surface); border-bottom: 1px solid var(--border);
      padding: 14px 24px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
    }
    .topbar-left { display: flex; align-items: center; gap: 14px; }
    .topbar-left img.aeneas-logo { height: 56px; width: 56px; object-fit: contain; border-radius: 50%; }
    .topbar-sep { width: 1px; height: 32px; background: var(--border); }
    .topbar h1 { margin: 0; font-size: 20px; font-weight: 800; }
    .topbar p { margin: 2px 0 0; font-size: 13px; color: var(--muted); }
    .topbar-right { display: flex; align-items: center; gap: 10px; }
    .topbar-right img.seal { width: 42px; height: 42px; object-fit: contain; }
    .search-input {
      padding: 9px 12px; border: 1px solid var(--border); border-radius: 9px;
      font-size: 14px; width: 220px; background: #f8fafc;
    }
    .search-input:focus { outline: 2px solid var(--teal); background: #fff; }

    .banner {
      margin: 14px 24px 0; padding: 12px 16px; border-radius: 9px;
      font-size: 14px; font-weight: 700; display: none; align-items: center; justify-content: space-between;
    }
    .banner.show { display: flex; }
    .banner.ok { background: #ecfdf5; border: 1px solid #a7f3d0; color: #065f46; }
    .banner.err { background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; }

    .content { padding: 20px 24px 36px; flex: 1; }
    .hidden { display: none !important; }

    /* 3-Step Guided Wizard (10-to-70 friendly) */
    .wizard-wrap { max-width: 780px; margin: 4px auto; }
    .wizard-card {
      background: var(--surface); border: 1px solid var(--border); border-top: 5px solid var(--teal);
      border-radius: var(--radius); padding: 26px; box-shadow: 0 2px 8px rgba(15,23,42,.04);
    }
    .stepper { display: flex; gap: 10px; margin-bottom: 22px; }
    .step-pill {
      flex: 1; padding: 10px 12px; border-radius: 9px; background: #f1f5f9;
      color: var(--muted); font-size: 13px; font-weight: 700; text-align: center;
      border: 1px solid var(--border);
    }
    .step-pill.active { background: #e6faf9; color: #006b66; border-color: var(--teal); }
    .step-pill.done { background: #ecfdf5; color: #065f46; border-color: #6ee7b7; }
    .wizard-title { margin: 0 0 6px; font-size: 23px; font-weight: 800; }
    .wizard-sub { margin: 0 0 18px; font-size: 15px; color: var(--muted); }
    .provider-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 12px; }
    .provider-card {
      border: 2px solid var(--border); background: #fff; border-radius: 11px;
      padding: 16px; text-align: left; cursor: pointer; transition: border-color .15s, background .15s;
    }
    .provider-card:hover { border-color: var(--teal); background: #f0fdfa; }
    .provider-card.selected { border-color: var(--teal); background: #e6faf9; }
    .provider-name { font-size: 16px; font-weight: 800; color: var(--text); }
    .provider-hint { font-size: 13px; color: var(--muted); margin-top: 4px; }

    .guide-box {
      background: #fff7f8; border: 1px solid #f5c2c9; border-radius: 11px;
      padding: 18px; margin-bottom: 18px;
    }
    .guide-steps { margin: 14px 0 10px; padding-left: 22px; font-size: 15px; }
    .guide-steps li { margin-bottom: 10px; }
    .guide-note {
      background: #fff; border: 1px solid var(--border); border-radius: 8px;
      padding: 10px 12px; font-size: 13px; color: var(--muted); margin-top: 10px;
    }

    .field { margin-bottom: 14px; }
    .field label { display: block; font-size: 14px; font-weight: 800; margin-bottom: 6px; }
    .field input, .field select, .field textarea {
      width: 100%; padding: 11px 13px; font-size: 15px; border: 1px solid var(--border);
      border-radius: 9px; background: #fff; color: var(--text);
    }
    .field input:focus, .field select:focus, .field textarea:focus { outline: 2px solid var(--teal); }
    .field-help { font-size: 13px; color: var(--muted); margin-top: 5px; }
    .wizard-actions { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-top: 20px; }

    details.advanced-box {
      margin-top: 16px; border: 1px solid var(--border); border-radius: 9px;
      padding: 10px 14px; background: #f8fafc;
    }
    details.advanced-box summary { cursor: pointer; font-weight: 700; font-size: 14px; color: var(--muted); }
    .adv-grid { display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 10px; margin-top: 12px; }

    /* Simple Add Bucket Bar */
    .add-bar {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 16px; margin-bottom: 18px;
    }
    .add-bar-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }
    .add-bar-row { display: grid; grid-template-columns: 1.2fr 2fr auto; gap: 10px; align-items: end; }
    .more-options {
      margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--border);
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
    }
    .starter-row {
      margin-top: 12px; padding-top: 10px; border-top: 1px solid #eef2f6;
      display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    }
    .starter-label { font-size: 13px; font-weight: 700; color: var(--muted); }
    .starter-chip {
      border: 1px solid var(--border); background: #f8fafc; color: var(--text);
      border-radius: 999px; padding: 5px 12px; font-size: 13px; font-weight: 700; cursor: pointer;
    }
    .starter-chip:hover { border-color: var(--teal); background: #e6faf9; color: #006b66; }

    /* Bucket Columns */
    .columns { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; align-items: start; }
    .col {
      background: var(--surface); border: 1px solid var(--border); border-top: 5px solid var(--teal);
      border-radius: var(--radius); overflow: hidden; display: flex; flex-direction: column;
    }
    .col.c-crimson { border-top-color: var(--crimson); }
    .col.c-amber { border-top-color: var(--amber); }
    .col.c-slate { border-top-color: var(--slate); }
    .col.c-other { border-top-color: #94a3b8; }
    .col-head { padding: 13px 14px; background: #f8fafc; border-bottom: 1px solid var(--border); }
    .col-head-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .col-name { font-size: 16px; font-weight: 800; margin: 0; }
    .col-unread {
      font-size: 12px; font-weight: 800; padding: 2px 9px; border-radius: 999px;
      background: var(--teal); color: #fff;
    }
    .col-unread.zero { background: #e2e8f0; color: var(--muted); }
    .col.c-crimson .col-unread:not(.zero) { background: var(--crimson); }
    .col.c-amber .col-unread:not(.zero) { background: var(--amber); }
    .col.c-slate .col-unread:not(.zero) { background: var(--slate); }
    .col-actions { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
    .col-keywords { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 9px; }
    .kw-tag {
      font-size: 12px; font-weight: 600; padding: 2px 8px; border-radius: 6px;
      background: #eef2f6; color: #334155;
    }

    .msg-list { max-height: 520px; overflow-y: auto; }
    .msg-card {
      width: 100%; border: 0; border-bottom: 1px solid #eef2f6; background: #fff;
      padding: 13px 14px; text-align: left; cursor: pointer; display: block;
    }
    .msg-card:hover { background: #f8fafc; }
    .msg-card.unread { background: #f0fdfa; }
    .msg-top { display: flex; justify-content: space-between; gap: 8px; font-size: 13px; color: var(--muted); margin-bottom: 3px; }
    .msg-sender { font-weight: 700; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .msg-subj { font-size: 14px; font-weight: 700; color: var(--text); margin-bottom: 4px; }
    .msg-snip { font-size: 13px; color: var(--muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .empty-col { padding: 24px 14px; text-align: center; color: var(--muted); font-size: 14px; }

    /* Reader Modal */
    .modal-bg {
      position: fixed; inset: 0; background: rgba(15,23,42,.5);
      display: none; align-items: center; justify-content: center; padding: 16px; z-index: 50;
    }
    .modal-bg.open { display: flex; }
    .modal {
      background: #fff; border-radius: var(--radius); max-width: 680px; width: 100%;
      max-height: 85vh; display: flex; flex-direction: column; overflow: hidden;
      box-shadow: 0 20px 50px rgba(0,0,0,.25);
    }
    .modal-head { padding: 16px 20px; background: #f8fafc; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; gap: 12px; }
    .modal-body { padding: 20px; overflow-y: auto; white-space: pre-wrap; font-size: 15px; line-height: 1.6; }

    @media (max-width: 900px) {
      .shell { flex-direction: column; }
      .sidebar { width: 100%; height: auto; position: static; flex: none; }
      .add-bar-row, .more-options, .adv-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div>
        <div class="brand-card">
          <div class="brand-row">
            <img src="/brand/tomey.png" alt="Tomey General Company" />
            <div>
              <div class="brand-sub">Tomey General</div>
              <div class="brand-title">AENEAS</div>
            </div>
          </div>
          <div class="brand-meta">
            <span id="sidebar-status">Ready to connect</span>
            <span id="sidebar-buckets">0 buckets</span>
          </div>
        </div>

        <nav class="nav">
          <button type="button" class="nav-btn active" id="nav-inbox">
            <span>My Inbox</span>
            <span class="badge hidden" id="nav-unread-badge">0</span>
          </button>
          <button type="button" class="nav-btn" id="nav-setup">
            <span>Connect Email</span>
          </button>
        </nav>

        <div class="sidebar-section">
          <div class="sidebar-label">Your Buckets</div>
          <div class="mini-list" id="sidebar-mini-list"></div>
        </div>
      </div>

      <div class="sidebar-section">
        <button type="button" class="btn btn-teal btn-block" id="btn-refresh">
          Check for New Mail
        </button>
        <div style="margin-top:8px; font-size:12px; color:#64748b; text-align:center;" id="last-sync-label">
          Not checked yet
        </div>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="topbar-left">
          <img class="aeneas-logo" src="/brand/aeneas.png" alt="AENEAS" />
          <div class="topbar-sep"></div>
          <div>
            <h1 id="page-title">My Inbox</h1>
            <p id="page-subtitle">Automated Email Navigation, Extraction And Sorting</p>
          </div>
        </div>
        <div class="topbar-right">
          <input type="search" id="search-box" class="search-input" placeholder="Search emails..." />
          <button type="button" class="btn btn-ghost btn-sm" id="btn-unread-filter">Unread Only</button>
          <img class="seal" src="/brand/tomey-seal.png" alt="Tomey General Seal" />
        </div>
      </header>

      <div class="banner" id="banner">
        <span id="banner-text"></span>
        <button type="button" class="btn btn-ghost btn-sm" id="banner-close">OK</button>
      </div>

      <main class="content">
        <!-- GUIDED 3-STEP SETUP WIZARD -->
        <section id="view-setup" class="wizard-wrap hidden">
          <div class="wizard-card">
            <div class="stepper">
              <div class="step-pill active" id="pill-1">1. Pick Email Company</div>
              <div class="step-pill" id="pill-2">2. Get Sign-In Code</div>
              <div class="step-pill" id="pill-3">3. Connect Inbox</div>
            </div>

            <!-- Step 1 -->
            <div id="wiz-step-1">
              <h2 class="wizard-title">Who is your email with?</h2>
              <p class="wizard-sub">Tap the company you use for email. We will set up all the technical stuff for you automatically.</p>
              <div class="provider-grid" id="provider-grid"></div>
              <div class="wizard-actions">
                <button type="button" class="btn btn-ghost" id="btn-skip-setup">Look at My Inbox First</button>
                <button type="button" class="btn btn-teal" id="btn-to-step-2">Next Step &rarr;</button>
              </div>
            </div>

            <!-- Step 2 -->
            <div id="wiz-step-2" class="hidden">
              <h2 class="wizard-title" id="step2-heading">Get your 16-letter App Password</h2>
              <p class="wizard-sub">To keep your account safe, email companies use a special 16-letter sign-in code for email apps instead of your regular password. It only takes 30 seconds.</p>
              <div class="guide-box">
                <a id="step2-link" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-crimson btn-block hidden">Open App Passwords Page</a>
                <ol class="guide-steps" id="step2-steps"></ol>
                <div class="guide-note" id="step2-note"></div>
              </div>
              <div class="wizard-actions">
                <button type="button" class="btn btn-ghost" id="btn-back-1">&larr; Back</button>
                <button type="button" class="btn btn-teal" id="btn-to-step-3">I Have My Code &rarr;</button>
              </div>
            </div>

            <!-- Step 3 -->
            <div id="wiz-step-3" class="hidden">
              <h2 class="wizard-title">Paste your email &amp; code</h2>
              <p class="wizard-sub">Everything stays right on your own computer. We never send your password anywhere else.</p>

              <div class="field">
                <label for="inp-email">Your Email Address</label>
                <input type="email" id="inp-email" placeholder="you@gmail.com" autocomplete="email" />
              </div>
              <div class="field">
                <label for="inp-pass">Your 16-Letter App Password</label>
                <input type="password" id="inp-pass" placeholder="Paste the 16-letter code here" autocomplete="off" />
                <div class="field-help" id="pass-help">Spaces do not matter — we clean them up automatically.</div>
              </div>

              <details class="advanced-box" id="adv-server-details">
                <summary>Advanced server settings (you usually do not need to touch this)</summary>
                <div class="adv-grid">
                  <div class="field">
                    <label for="inp-host">IMAP Server</label>
                    <input type="text" id="inp-host" />
                  </div>
                  <div class="field">
                    <label for="inp-port">Port</label>
                    <input type="number" id="inp-port" value="993" />
                  </div>
                  <div class="field">
                    <label for="inp-folder">Folder</label>
                    <input type="text" id="inp-folder" value="INBOX" />
                  </div>
                </div>
              </details>

              <div class="wizard-actions">
                <button type="button" class="btn btn-ghost" id="btn-back-2">&larr; Back</button>
                <button type="button" class="btn btn-teal" id="btn-connect-now">Connect &amp; Check My Mail</button>
              </div>
            </div>

            <details class="advanced-box" style="margin-top:24px;">
              <summary>Advanced: Edit or back up rules.json directly</summary>
              <div style="margin-top:12px;">
                <textarea id="json-editor" rows="10" style="width:100%; font-family:monospace; font-size:12px; padding:10px; border:1px solid #cbd5e1; border-radius:8px;"></textarea>
                <div style="margin-top:8px; display:flex; gap:8px;">
                  <button type="button" class="btn btn-teal btn-sm" id="btn-save-json">Apply JSON Rules</button>
                </div>
              </div>
            </details>
          </div>
        </section>

        <!-- SIMPLE BUCKET DASHBOARD -->
        <section id="view-inbox">
          <div class="add-bar">
            <div class="add-bar-top">
              <strong id="bar-title" style="font-size:16px;">Add a New Bucket</strong>
              <div style="display:flex; gap:10px; align-items:center;">
                <button type="button" class="btn btn-ghost btn-sm" id="btn-toggle-more">More options</button>
                <button type="button" class="btn btn-ghost btn-sm hidden" id="btn-cancel-edit">Cancel edit</button>
              </div>
            </div>

            <form id="rule-form">
              <div class="add-bar-row">
                <div class="field" style="margin:0;">
                  <label for="r-name">Bucket Name</label>
                  <input type="text" id="r-name" placeholder="Example: Bills &amp; Receipts" />
                </div>
                <div class="field" style="margin:0;">
                  <label for="r-keywords">Words to look for (separate with commas)</label>
                  <input type="text" id="r-keywords" placeholder="Example: invoice, receipt, bill, payment" />
                </div>
                <button type="submit" class="btn btn-teal" id="btn-save-rule">+ Add Bucket</button>
              </div>

              <div class="more-options hidden" id="more-options">
                <div class="field" style="margin:0;">
                  <label for="r-sender">Only from people/domains</label>
                  <input type="text" id="r-sender" placeholder="Example: @amazon.com, mom@gmail.com" />
                </div>
                <div class="field" style="margin:0;">
                  <label for="r-mode">How should words match?</label>
                  <select id="r-mode">
                    <option value="any">Match ANY word (easiest)</option>
                    <option value="all">Must contain ALL words</option>
                  </select>
                </div>
                <div class="field" style="margin:0;">
                  <label for="r-exclude">Skip emails containing</label>
                  <input type="text" id="r-exclude" placeholder="Example: unsubscribe, sale" />
                </div>
                <div class="field" style="margin:0;">
                  <label for="r-color">Bucket Color</label>
                  <select id="r-color">
                    <option value="teal">Teal</option>
                    <option value="crimson">Red</option>
                    <option value="amber">Gold</option>
                    <option value="slate">Dark Gray</option>
                  </select>
                </div>
              </div>
            </form>

            <div class="starter-row">
              <span class="starter-label">Quick 1-click buckets:</span>
              <button type="button" class="starter-chip" data-tpl="bills">+ Bills &amp; Receipts</button>
              <button type="button" class="starter-chip" data-tpl="packages">+ Packages &amp; Orders</button>
              <button type="button" class="starter-chip" data-tpl="family">+ Family &amp; Friends</button>
              <button type="button" class="starter-chip" data-tpl="work">+ Work &amp; Quotes</button>
            </div>
          </div>

          <div class="columns" id="columns"></div>
        </section>
      </main>
    </div>
  </div>

  <!-- Safe Plain-Text Email Reader -->
  <div class="modal-bg" id="reader-modal">
    <div class="modal">
      <div class="modal-head">
        <div>
          <h3 style="margin:0; font-size:17px;" id="reader-subject"></h3>
          <div style="font-size:13px; color:#475569; margin-top:4px;" id="reader-meta"></div>
        </div>
        <div style="display:flex; gap:8px; align-items:flex-start;">
          <button type="button" class="btn btn-ghost btn-sm" id="reader-toggle-read">Mark Unread</button>
          <button type="button" class="btn btn-ghost btn-sm" id="reader-close">Close</button>
        </div>
      </div>
      <div class="modal-body" id="reader-body"></div>
    </div>
  </div>

  <script>
  (() => {
    const STARTERS = {
      bills: { name: "Bills & Receipts", keywords: ["invoice", "receipt", "bill", "payment", "statement"], match_mode: "any", color: "teal" },
      packages: { name: "Packages & Orders", keywords: ["shipped", "tracking", "delivery", "order confirmed", "package"], match_mode: "any", color: "amber" },
      family: { name: "Family & Friends", keywords: ["dinner", "weekend", "birthday", "photos", "visit"], match_mode: "any", color: "crimson" },
      work: { name: "Work & Quotes", keywords: ["quote", "estimate", "urgent", "meeting", "schedule"], match_mode: "any", color: "slate" }
    };

    let state = null;
    let currentView = "inbox";
    let wizardStep = 1;
    let selectedProvider = "gmail";
    let editingRuleId = null;
    let unreadOnly = false;
    let openMsg = null;
    let autoWizardShown = false;

    const $ = (id) => document.getElementById(id);

    function showBanner(text, tone = "ok") {
      const b = $("banner");
      $("banner-text").textContent = text;
      b.className = "banner show " + tone;
    }

    function hideBanner() { $("banner").className = "banner"; }

    async function api(url, opts = {}) {
      const res = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...opts,
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || ("Request failed (" + res.status + ")"));
      return data;
    }

    function setView(view) {
      currentView = view;
      $("view-inbox").classList.toggle("hidden", view !== "inbox");
      $("view-setup").classList.toggle("hidden", view !== "setup");
      $("nav-inbox").classList.toggle("active", view === "inbox");
      $("nav-setup").classList.toggle("active", view === "setup");
      $("page-title").textContent = view === "inbox" ? "My Inbox" : "Connect Your Email";
      $("page-subtitle").textContent = view === "inbox"
        ? "Automated Email Navigation, Extraction And Sorting"
        : "3 quick steps — no tech skills needed.";
    }

    function setWizardStep(step) {
      wizardStep = step;
      [1, 2, 3].forEach((n) => {
        $("wiz-step-" + n).classList.toggle("hidden", n !== step);
        const pill = $("pill-" + n);
        pill.className = "step-pill" + (n === step ? " active" : (n < step ? " done" : ""));
      });
      renderPresetGuide();
    }

    function getPreset(id) {
      if (!state || !state.presets) return null;
      return state.presets.find((p) => p.id === id) || state.presets[0];
    }

    function renderProviders() {
      const grid = $("provider-grid");
      grid.textContent = "";
      (state.presets || []).forEach((p) => {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "provider-card" + (p.id === selectedProvider ? " selected" : "");
        const name = document.createElement("div");
        name.className = "provider-name";
        name.textContent = p.label;
        const hint = document.createElement("div");
        hint.className = "provider-hint";
        hint.textContent = p.username_hint;
        card.appendChild(name);
        card.appendChild(hint);
        card.addEventListener("click", () => {
          selectedProvider = p.id;
          $("inp-host").value = p.imap_host || "";
          $("inp-port").value = p.imap_port || 993;
          $("inp-folder").value = p.default_folder || "INBOX";
          $("inp-email").placeholder = p.username_hint || "you@example.com";
          if (p.id === "custom") $("adv-server-details").open = true;
          renderProviders();
          setWizardStep(2);
        });
        grid.appendChild(card);
      });
    }

    function renderPresetGuide() {
      const p = getPreset(selectedProvider);
      if (!p) return;
      $("step2-heading").textContent = "Get your " + p.label + " sign-in code";
      const link = $("step2-link");
      if (p.app_password_url && p.app_password_url.startsWith("https://")) {
        link.href = p.app_password_url;
        link.textContent = p.app_password_label || "Open App Passwords Page";
        link.classList.remove("hidden");
      } else {
        link.classList.add("hidden");
      }
      const ol = $("step2-steps");
      ol.textContent = "";
      (p.steps || []).forEach((s) => {
        const li = document.createElement("li");
        li.textContent = s;
        ol.appendChild(li);
      });
      $("step2-note").textContent = p.notes || "";
      $("inp-email").placeholder = p.username_hint || "you@example.com";
    }

    function renderSidebar() {
      const settings = state.settings || {};
      const configured = Boolean(settings.imap_username && settings.has_password);
      $("sidebar-status").textContent = configured ? settings.imap_username : "Not connected yet";
      $("sidebar-buckets").textContent = (state.rules || []).length + " buckets";

      const dash = state.dashboard || {};
      const totalUnread = dash.total_unread || 0;
      const badge = $("nav-unread-badge");
      badge.textContent = String(totalUnread);
      badge.classList.toggle("hidden", totalUnread === 0);

      const sync = state.sync_state || {};
      $("last-sync-label").textContent = sync.last_sync_at ? ("Checked " + sync.last_sync_at) : "Not checked yet";

      const list = $("sidebar-mini-list");
      list.textContent = "";
      (dash.buckets || []).forEach((b) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "mini-item";
        const left = document.createElement("span");
        left.style.display = "flex";
        left.style.alignItems = "center";
        const dot = document.createElement("span");
        dot.className = "dot dot-" + (b.rule.color || "teal");
        const nm = document.createElement("span");
        nm.textContent = b.rule.name;
        left.appendChild(dot);
        left.appendChild(nm);
        const right = document.createElement("span");
        right.textContent = b.unread_count > 0 ? (b.unread_count + " new") : String(b.total_count);
        right.style.fontSize = "12px";
        right.style.color = b.unread_count > 0 ? "#c9031e" : "#64748b";
        btn.appendChild(left);
        btn.appendChild(right);
        btn.addEventListener("click", () => startEditRule(b.rule));
        list.appendChild(btn);
      });
    }

    function makeMessageCard(m) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "msg-card" + (m.is_read ? "" : " unread");
      const top = document.createElement("div");
      top.className = "msg-top";
      const sender = document.createElement("span");
      sender.className = "msg-sender";
      sender.textContent = (m.is_read ? "" : "● ") + (m.sender_name || m.sender_email || "Unknown sender");
      const dt = document.createElement("span");
      dt.textContent = m.received_at || "";
      top.appendChild(sender);
      top.appendChild(dt);

      const subj = document.createElement("div");
      subj.className = "msg-subj";
      subj.textContent = m.subject || "(No subject)";

      const snip = document.createElement("div");
      snip.className = "msg-snip";
      snip.textContent = m.snippet || "";

      btn.appendChild(top);
      btn.appendChild(subj);
      btn.appendChild(snip);
      btn.addEventListener("click", () => openMessage(m.id));
      return btn;
    }

    function renderColumns() {
      const container = $("columns");
      container.textContent = "";
      const dash = state.dashboard || {};

      (dash.buckets || []).forEach((b) => {
        const rule = b.rule;
        const col = document.createElement("div");
        col.className = "col c-" + (rule.color || "teal");

        const head = document.createElement("div");
        head.className = "col-head";
        const top = document.createElement("div");
        top.className = "col-head-top";
        const h2 = document.createElement("h2");
        h2.className = "col-name";
        h2.textContent = rule.name;
        const unread = document.createElement("span");
        unread.className = "col-unread" + (b.unread_count === 0 ? " zero" : "");
        unread.textContent = b.unread_count + " unread";
        top.appendChild(h2);
        top.appendChild(unread);
        head.appendChild(top);

        const kws = document.createElement("div");
        kws.className = "col-keywords";
        (rule.keywords || []).forEach((k) => {
          const span = document.createElement("span");
          span.className = "kw-tag";
          span.textContent = k;
          kws.appendChild(span);
        });
        if (rule.sender_filter) {
          const sf = document.createElement("span");
          sf.className = "kw-tag";
          sf.textContent = "from: " + rule.sender_filter;
          kws.appendChild(sf);
        }
        head.appendChild(kws);

        const acts = document.createElement("div");
        acts.className = "col-actions";
        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-ghost btn-sm";
        editBtn.textContent = "Edit";
        editBtn.addEventListener("click", () => startEditRule(rule));

        const readBtn = document.createElement("button");
        readBtn.type = "button";
        readBtn.className = "btn btn-ghost btn-sm";
        readBtn.textContent = "Mark All Read";
        readBtn.disabled = b.unread_count === 0;
        readBtn.addEventListener("click", async () => {
          await api("/api/buckets/" + encodeURIComponent(rule.id) + "/read", { method: "POST", body: "{}" });
          await refreshState();
        });

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn btn-ghost btn-sm";
        delBtn.textContent = "Remove";
        delBtn.addEventListener("click", async () => {
          await api("/api/rules/" + encodeURIComponent(rule.id), { method: "DELETE" });
          showBanner('Removed bucket "' + rule.name + '".');
          await refreshState();
        });

        acts.appendChild(editBtn);
        acts.appendChild(readBtn);
        acts.appendChild(delBtn);
        head.appendChild(acts);
        col.appendChild(head);

        const list = document.createElement("div");
        list.className = "msg-list";
        if (!b.messages || b.messages.length === 0) {
          const empty = document.createElement("div");
          empty.className = "empty-col";
          empty.textContent = "No emails in this bucket yet.";
          list.appendChild(empty);
        } else {
          b.messages.forEach((m) => list.appendChild(makeMessageCard(m)));
        }
        col.appendChild(list);
        container.appendChild(col);
      });

      // Everything Else (unmatched)
      const otherCol = document.createElement("div");
      otherCol.className = "col c-other";
      const oHead = document.createElement("div");
      oHead.className = "col-head";
      const oTop = document.createElement("div");
      oTop.className = "col-head-top";
      const oh2 = document.createElement("h2");
      oh2.className = "col-name";
      oh2.textContent = "Everything Else";
      const oCount = document.createElement("span");
      oCount.className = "col-unread zero";
      oCount.textContent = String((dash.unmatched || []).length);
      oTop.appendChild(oh2);
      oTop.appendChild(oCount);
      oHead.appendChild(oTop);
      otherCol.appendChild(oHead);

      const oList = document.createElement("div");
      oList.className = "msg-list";
      if (!dash.unmatched || dash.unmatched.length === 0) {
        const empty = document.createElement("div");
        empty.className = "empty-col";
        empty.textContent = "All caught up! Everything is sorted into your buckets.";
        oList.appendChild(empty);
      } else {
        dash.unmatched.forEach((m) => oList.appendChild(makeMessageCard(m)));
      }
      otherCol.appendChild(oList);
      container.appendChild(otherCol);
    }

    function startEditRule(rule) {
      editingRuleId = rule.id;
      $("bar-title").textContent = 'Editing "' + rule.name + '"';
      $("r-name").value = rule.name || "";
      $("r-keywords").value = (rule.keywords || []).join(", ");
      $("r-sender").value = rule.sender_filter || "";
      $("r-mode").value = rule.match_mode || "any";
      $("r-exclude").value = (rule.exclude_keywords || []).join(", ");
      $("r-color").value = rule.color || "teal";
      $("btn-save-rule").textContent = "Save Changes";
      $("btn-cancel-edit").classList.remove("hidden");
      if (rule.sender_filter || rule.match_mode === "all" || (rule.exclude_keywords || []).length > 0) {
        $("more-options").classList.remove("hidden");
      }
      setView("inbox");
      $("r-name").focus();
    }

    function resetRuleForm() {
      editingRuleId = null;
      $("bar-title").textContent = "Add a New Bucket";
      $("r-name").value = "";
      $("r-keywords").value = "";
      $("r-sender").value = "";
      $("r-mode").value = "any";
      $("r-exclude").value = "";
      $("r-color").value = "teal";
      $("btn-save-rule").textContent = "+ Add Bucket";
      $("btn-cancel-edit").classList.add("hidden");
    }

    async function openMessage(id) {
      const msg = await api("/api/messages/" + id);
      openMsg = msg;
      $("reader-subject").textContent = msg.subject || "(No subject)";
      $("reader-meta").textContent = (msg.sender_name ? msg.sender_name + " <" + msg.sender_email + ">" : msg.sender_email) + "  •  " + (msg.received_at || "");
      $("reader-body").textContent = msg.body_text || msg.snippet || "";
      $("reader-toggle-read").textContent = "Mark Unread";
      $("reader-modal").classList.add("open");
      if (!msg.is_read) {
        await api("/api/messages/" + id + "/read", { method: "POST", body: JSON.stringify({ is_read: true }) });
        openMsg.is_read = true;
        await refreshState();
      }
    }

    async function refreshState() {
      const q = encodeURIComponent($("search-box").value.trim());
      const u = unreadOnly ? "1" : "0";
      state = await api("/api/state?q=" + q + "&unread=" + u);
      const s = state.settings || {};
      selectedProvider = s.provider || "gmail";
      $("inp-email").value = s.imap_username || "";
      $("inp-host").value = s.imap_host || (getPreset(selectedProvider)?.imap_host || "");
      $("inp-port").value = s.imap_port || 993;
      $("inp-folder").value = s.imap_folder || "INBOX";
      $("pass-help").textContent = s.has_password
        ? "A sign-in code is already saved on this computer. Leave blank to keep it, or paste a new one to replace it."
        : "Spaces do not matter — we clean them up automatically.";
      $("json-editor").value = JSON.stringify({ schema_version: 1, rules: state.rules || [] }, null, 2);

      renderProviders();
      renderPresetGuide();
      renderSidebar();
      renderColumns();

      // First-run magic: if no email is connected yet, greet them with the 3-step guided wizard automatically
      if (!autoWizardShown && (!s.imap_username || !s.has_password)) {
        autoWizardShown = true;
        setView("setup");
        setWizardStep(1);
      }
    }

    // Wire events
    $("nav-inbox").addEventListener("click", () => setView("inbox"));
    $("nav-setup").addEventListener("click", () => { setView("setup"); setWizardStep(1); });
    $("btn-skip-setup").addEventListener("click", () => setView("inbox"));
    $("btn-to-step-2").addEventListener("click", () => setWizardStep(2));
    $("btn-back-1").addEventListener("click", () => setWizardStep(1));
    $("btn-to-step-3").addEventListener("click", () => setWizardStep(3));
    $("btn-back-2").addEventListener("click", () => setWizardStep(2));
    $("banner-close").addEventListener("click", hideBanner);
    $("btn-toggle-more").addEventListener("click", () => $("more-options").classList.toggle("hidden"));
    $("btn-cancel-edit").addEventListener("click", resetRuleForm);

    $("btn-unread-filter").addEventListener("click", async () => {
      unreadOnly = !unreadOnly;
      $("btn-unread-filter").className = unreadOnly ? "btn btn-crimson btn-sm" : "btn btn-ghost btn-sm";
      await refreshState();
    });

    let searchTimer = null;
    $("search-box").addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(refreshState, 180);
    });

    $("btn-connect-now").addEventListener("click", async () => {
      const btn = $("btn-connect-now");
      btn.disabled = true;
      btn.textContent = "Connecting...";
      try {
        const payload = {
          provider: selectedProvider,
          imap_host: $("inp-host").value.trim(),
          imap_port: Number($("inp-port").value) || 993,
          imap_folder: $("inp-folder").value.trim() || "INBOX",
          imap_username: $("inp-email").value.trim(),
          app_password: $("inp-pass").value.trim(),
        };
        await api("/api/settings", { method: "POST", body: JSON.stringify(payload) });
        const test = await api("/api/settings/test", { method: "POST", body: JSON.stringify(payload) });
        if (!test.ok) {
          showBanner(test.error || "Could not sign in — double-check your email and 16-letter app password.", "err");
          return;
        }
        $("inp-pass").value = "";
        await api("/api/sync", { method: "POST", body: "{}" });
        await refreshState();
        setView("inbox");
        showBanner("All set! Your email is connected and sorted into your buckets.");
      } catch (err) {
        showBanner(err.message, "err");
      } finally {
        btn.disabled = false;
        btn.textContent = "Connect & Check My Mail";
      }
    });

    $("btn-refresh").addEventListener("click", async () => {
      const btn = $("btn-refresh");
      btn.disabled = true;
      btn.textContent = "Checking mail...";
      try {
        const res = await api("/api/sync", { method: "POST", body: "{}" });
        await refreshState();
        if (res.ok) {
          showBanner("Inbox updated! " + (res.imported || 0) + " new emails pulled in.");
        } else {
          showBanner(res.error || "Connect your email first using the Connect Email button.", "err");
        }
      } catch (err) {
        showBanner(err.message, "err");
      } finally {
        btn.disabled = false;
        btn.textContent = "Check for New Mail";
      }
    });

    $("rule-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const payload = {
          name: $("r-name").value.trim(),
          keywords: $("r-keywords").value,
          sender_filter: $("r-sender").value.trim(),
          match_mode: $("r-mode").value,
          exclude_keywords: $("r-exclude").value,
          color: $("r-color").value,
        };
        if (editingRuleId) {
          await api("/api/rules/" + encodeURIComponent(editingRuleId), { method: "PUT", body: JSON.stringify(payload) });
          showBanner('Updated bucket "' + payload.name + '".');
        } else {
          await api("/api/rules", { method: "POST", body: JSON.stringify(payload) });
          showBanner('Added bucket "' + payload.name + '" and sorted your emails!');
        }
        resetRuleForm();
        await refreshState();
      } catch (err) {
        showBanner(err.message, "err");
      }
    });

    document.querySelectorAll(".starter-chip").forEach((chip) => {
      chip.addEventListener("click", async () => {
        const tpl = STARTERS[chip.dataset.tpl];
        if (!tpl) return;
        try {
          await api("/api/rules", { method: "POST", body: JSON.stringify(tpl) });
          showBanner('Added "' + tpl.name + '" bucket!');
          await refreshState();
        } catch (err) {
          showBanner(err.message, "err");
        }
      });
    });

    $("btn-save-json").addEventListener("click", async () => {
      try {
        const parsed = JSON.parse($("json-editor").value);
        const list = Array.isArray(parsed) ? parsed : parsed.rules;
        await api("/api/rules/bulk", { method: "PUT", body: JSON.stringify({ rules: list }) });
        showBanner("Saved rules.json and re-sorted your inbox.");
        await refreshState();
      } catch (err) {
        showBanner("JSON error: " + err.message, "err");
      }
    });

    $("reader-close").addEventListener("click", () => $("reader-modal").classList.remove("open"));
    $("reader-modal").addEventListener("click", (e) => {
      if (e.target === $("reader-modal")) $("reader-modal").classList.remove("open");
    });
    $("reader-toggle-read").addEventListener("click", async () => {
      if (!openMsg) return;
      const next = !openMsg.is_read;
      await api("/api/messages/" + openMsg.id + "/read", { method: "POST", body: JSON.stringify({ is_read: next }) });
      openMsg.is_read = next;
      $("reader-toggle-read").textContent = next ? "Mark Unread" : "Mark Read";
      await refreshState();
    });

    refreshState().catch((err) => showBanner(err.message, "err"));
  })();
  </script>
</body>
</html>
"""
