"""Bucketized WALT Mail Dashboard UI (preserving WALT/MAVIS layout & Tomey General branding).

Swaps WALT's fixed service-ticket columns for user-created keyword buckets with:
  - Provider preset dropdowns (Gmail, Yahoo, Outlook, GMX, iCloud, Custom)
  - Direct App Password helper links & 3-step setup instructions
  - Easy Add / Edit Keyword Bar (bucket name, keywords, ANY/ALL mode, sender filter)
  - Unread count badges per bucket + one-click Refresh Inbox
  - Local rules.json inspector/editor + safe plain-text message reader modal
"""
from __future__ import annotations

WALT_MAIL_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>WALT Mail — Tomey General Company, LLC</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #000000;
      --bg-elevated: #111315;
      --bg-card: #161a1d;
      --teal: #00beb6;
      --teal-hover: #009f99;
      --teal-deep: #008a84;
      --border-aqua: #00c4bf;
      --crimson: #c9031e;
      --crimson-dark: #a20218;
      --amber: #d97706;
      --ink: #ffffff;
      --ink-muted: #d1d5db;
      --line: rgba(255, 255, 255, 0.22);
      --line-strong: rgba(255, 255, 255, 0.45);
      --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      min-height: 100%;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 15px;
      line-height: 1.45;
    }
    a { color: #ffffff; }
    button, input, select, textarea { font: inherit; }

    /* WALT / MAVIS 233px Sidebar + Workspace Layout */
    .dashboard-layout {
      display: grid;
      grid-template-columns: 233px minmax(0, 1fr);
      gap: 22px;
      max-width: 1520px;
      margin: 0 auto;
      padding: 16px;
      min-height: 100vh;
    }
    .sidebar {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      min-width: 0;
    }
    .sidebar-brand {
      border-radius: 15px;
      border: 3px solid var(--border-aqua);
      background: var(--crimson);
      height: 145px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 18px;
      padding: 10px;
    }
    .sidebar-brand img {
      max-width: 170px;
      max-height: 112px;
      object-fit: contain;
    }
    .sidebar-links {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .nav-btn {
      background: var(--teal);
      color: #ffffff;
      border: 0;
      border-radius: 13px;
      font-size: 16px;
      font-weight: 700;
      padding: 14px 16px;
      text-align: left;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      transition: background 140ms ease;
    }
    .nav-btn:hover { background: var(--teal-hover); }
    .nav-btn.active {
      background: var(--teal-deep);
      outline: 2px solid #ffffff;
    }
    .nav-count {
      background: rgba(0, 0, 0, 0.35);
      border: 1px solid rgba(255, 255, 255, 0.5);
      border-radius: 999px;
      padding: 2px 9px;
      font-size: 12px;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
    }
    .sidebar-bottom {
      border-top: 3px solid var(--border-aqua);
      margin-top: 32px;
      padding-top: 14px;
      font-size: 12px;
      color: var(--ink-muted);
      line-height: 1.5;
    }
    .sidebar-bottom strong { color: #ffffff; display: block; margin-bottom: 4px; }

    /* Main Workspace Header */
    .dashboard-workspace { min-width: 0; }
    .dashboard-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      min-height: 118px;
      flex-wrap: wrap;
    }
    .dashboard-title {
      display: flex;
      gap: 20px;
      align-items: center;
      min-width: 0;
    }
    .dashboard-title strong {
      font-size: 46px;
      line-height: 1.05;
      font-weight: 800;
      letter-spacing: -0.01em;
    }
    .dashboard-title small {
      display: block;
      font-size: 15px;
      color: var(--ink-muted);
      margin-top: 4px;
    }
    .dashboard-title .separator {
      height: 76px;
      border-left: 3px solid #ffffff;
      flex: none;
    }
    .seal-box {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .seal-box img {
      width: 68px;
      height: 68px;
      object-fit: contain;
    }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .btn {
      background: var(--teal);
      color: #ffffff;
      border: 1px solid rgba(255, 255, 255, 0.75);
      border-radius: 9px;
      padding: 10px 16px;
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
      white-space: nowrap;
      transition: background 140ms ease;
    }
    .btn:hover { background: var(--teal-hover); }
    .btn:disabled { opacity: 0.55; cursor: not-allowed; }
    .btn.crimson { background: var(--crimson); }
    .btn.crimson:hover { background: var(--crimson-dark); }
    .btn.dark { background: #14171a; }
    .btn.dark:hover { background: #23282e; }
    .btn.small { padding: 6px 11px; font-size: 12px; border-radius: 7px; }

    .header-rule {
      border: 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.75);
      margin: 12px 0 18px;
    }

    /* Status / Sync Notice */
    .status-banner {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: var(--bg-elevated);
      border: 1px solid var(--border-aqua);
      border-radius: 10px;
      padding: 10px 14px;
      margin-bottom: 16px;
      font-size: 13px;
    }
    .status-banner.error { border-color: var(--crimson); background: #22090d; }
    .status-meta { font-family: var(--font-mono); font-size: 12px; color: var(--ink-muted); font-variant-numeric: tabular-nums; }

    /* Easy Add / Edit Keyword Bar */
    .keyword-bar {
      background: var(--teal);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 18px;
      color: #ffffff;
    }
    .keyword-bar-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 12px;
      flex-wrap: wrap;
    }
    .keyword-bar-head h2 {
      margin: 0;
      font-size: 18px;
      font-weight: 800;
    }
    .keyword-grid {
      display: grid;
      grid-template-columns: 1.1fr 1.6fr 0.75fr 1.1fr auto;
      gap: 10px;
      align-items: end;
    }
    .field-group { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
    .field-group label { font-size: 12px; font-weight: 700; color: #ffffff; }
    .field-group input, .field-group select, .field-group textarea {
      width: 100%;
      background: #007f7b;
      color: #ffffff;
      border: 1px solid rgba(255, 255, 255, 0.85);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 13px;
    }
    .field-group input::placeholder, .field-group textarea::placeholder {
      color: rgba(255, 255, 255, 0.78);
    }
    .dark-field input, .dark-field select, .dark-field textarea {
      background: #0b0e11;
      border-color: var(--line-strong);
    }

    /* Filter Toolbar */
    .toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 16px;
      flex-wrap: wrap;
    }
    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      flex: 1;
    }
    .search-input {
      background: var(--bg-elevated);
      color: #ffffff;
      border: 1px solid var(--line-strong);
      border-radius: 8px;
      padding: 8px 12px;
      min-width: 240px;
      flex: 1;
      max-width: 420px;
      font-size: 14px;
    }
    .toggle-label {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }

    /* Bucketized Dashboard Columns */
    .buckets-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
      gap: 16px;
      align-items: start;
    }
    .bucket-col {
      background: var(--bg-card);
      border: 2px solid var(--border-aqua);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }
    .bucket-col.accent-crimson { border-color: var(--crimson); }
    .bucket-col.accent-amber { border-color: var(--amber); }
    .bucket-col.accent-slate { border-color: rgba(255, 255, 255, 0.35); }

    .bucket-head {
      background: var(--teal);
      padding: 13px 14px;
      color: #ffffff;
    }
    .bucket-col.accent-crimson .bucket-head { background: var(--crimson); }
    .bucket-col.accent-amber .bucket-head { background: #b45309; }
    .bucket-col.accent-slate .bucket-head { background: #262b31; }

    .bucket-head-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .bucket-name {
      margin: 0;
      font-size: 17px;
      font-weight: 800;
      line-height: 1.2;
    }
    .unread-badge {
      background: #000000;
      color: #ffffff;
      border: 1px solid rgba(255, 255, 255, 0.85);
      border-radius: 999px;
      padding: 2px 10px;
      font-size: 12px;
      font-weight: 800;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    .unread-badge.zero { opacity: 0.65; }
    .bucket-meta {
      margin-top: 6px;
      font-size: 12px;
      opacity: 0.95;
      line-height: 1.4;
      word-break: break-word;
    }
    .bucket-actions {
      display: flex;
      align-items: center;
      gap: 6px;
      margin-top: 9px;
      flex-wrap: wrap;
    }
    .bucket-body {
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      max-height: 540px;
      overflow-y: auto;
    }
    .mail-card {
      background: #0b0d0f;
      border: 1px solid var(--line);
      border-radius: 9px;
      padding: 10px 12px;
      cursor: pointer;
      transition: border-color 140ms ease, background 140ms ease;
    }
    .mail-card:hover {
      border-color: var(--border-aqua);
      background: #12171b;
    }
    .mail-card.unread {
      border-color: #ffffff;
      background: #131c1e;
    }
    .mail-top {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      font-size: 12px;
      color: var(--ink-muted);
    }
    .mail-sender {
      font-weight: 700;
      color: #ffffff;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .mail-date {
      font-family: var(--font-mono);
      font-size: 11px;
      white-space: nowrap;
      flex: none;
    }
    .mail-subject {
      margin-top: 4px;
      font-size: 14px;
      font-weight: 700;
      color: #ffffff;
      word-break: break-word;
    }
    .mail-snippet {
      margin-top: 4px;
      font-size: 12px;
      color: var(--ink-muted);
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .mail-hits {
      margin-top: 6px;
      font-size: 11px;
      font-family: var(--font-mono);
      color: #7ef9f4;
    }
    .bucket-empty {
      padding: 20px 12px;
      text-align: center;
      font-size: 13px;
      color: var(--ink-muted);
    }

    /* Setup & Rules Views */
    .panel {
      background: var(--bg-card);
      border: 2px solid var(--border-aqua);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 18px;
    }
    .panel h2 { margin: 0 0 12px; font-size: 20px; }
    .setup-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .helper-box {
      background: #0b1617;
      border: 1px solid var(--border-aqua);
      border-radius: 10px;
      padding: 16px;
      margin-top: 16px;
    }
    .helper-box h3 { margin: 0 0 8px; font-size: 16px; color: #7ef9f4; }
    .helper-box ol { margin: 8px 0 12px; padding-left: 20px; }
    .helper-box li { margin: 6px 0; font-size: 14px; color: #ffffff; }
    .helper-link {
      display: inline-block;
      background: var(--crimson);
      color: #ffffff;
      text-decoration: none;
      font-weight: 700;
      padding: 9px 14px;
      border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.8);
      font-size: 13px;
    }
    .helper-link:hover { background: var(--crimson-dark); }
    .json-editor {
      width: 100%;
      min-height: 360px;
      background: #080a0c;
      color: #e2e8f0;
      border: 1px solid var(--line-strong);
      border-radius: 10px;
      padding: 14px;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.5;
      resize: vertical;
    }

    /* Safe Plain-Text Reader Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.78);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }
    .modal-card {
      background: var(--bg-card);
      border: 2px solid var(--border-aqua);
      border-radius: 14px;
      width: 100%;
      max-width: 760px;
      max-height: 88vh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .modal-head {
      background: var(--teal);
      padding: 14px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .modal-head h3 { margin: 0; font-size: 18px; }
    .modal-meta {
      padding: 12px 18px;
      border-bottom: 1px solid var(--line);
      font-size: 13px;
      color: var(--ink-muted);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 10px;
    }
    .modal-body {
      padding: 18px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 14px;
      line-height: 1.6;
      background: #090b0d;
      flex: 1;
    }
    .modal-foot {
      padding: 12px 18px;
      border-top: 1px solid var(--line);
      display: flex;
      justify-content: flex-end;
      gap: 10px;
    }

    .view { display: none; }
    .view.active { display: block; }

    @media (max-width: 1080px) {
      .keyword-grid { grid-template-columns: 1fr 1fr; }
      .setup-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 820px) {
      .dashboard-layout { grid-template-columns: 1fr; }
      .sidebar-brand { height: 100px; }
      .sidebar-links { flex-direction: row; flex-wrap: wrap; }
      .nav-btn { flex: 1; min-width: 140px; }
      .sidebar-bottom { display: none; }
      .dashboard-title strong { font-size: 32px; }
    }
  </style>
</head>
<body>
  <div class="dashboard-layout">
    <aside class="sidebar">
      <div>
        <div class="sidebar-brand">
          <img src="/brand/tomey.png" alt="Tomey General Company, LLC" />
        </div>
        <div class="sidebar-links">
          <button class="nav-btn active" data-view="buckets" id="nav-buckets">
            <span>Buckets</span>
            <span class="nav-count" id="nav-unread-count">0</span>
          </button>
          <button class="nav-btn" data-view="setup" id="nav-setup">
            <span>Mailbox Setup</span>
          </button>
          <button class="nav-btn" data-view="rules" id="nav-rules">
            <span>JSON Rules</span>
          </button>
        </div>
      </div>
      <div class="sidebar-bottom">
        <strong>WALT Mail</strong>
        Local-first IMAP keyword-bucket organizer by Tomey General Company, LLC.<br />
        Zero cloud relay · Direct IMAP4-SSL.
      </div>
    </aside>

    <div class="dashboard-workspace">
      <header class="dashboard-header">
        <div class="dashboard-title">
          <div>
            <strong>WALT MAIL</strong>
            <small>Keyword-Bucket IMAP Desk · Local Rule Engine</small>
          </div>
          <div class="separator" aria-hidden="true"></div>
          <div class="seal-box">
            <img src="/brand/tomey-seal.png" alt="Tomey General Company Seal of Quality" />
          </div>
        </div>
        <div class="header-actions">
          <button class="btn" id="btn-refresh">Refresh Inbox</button>
          <button class="btn dark" id="btn-open-setup">Mailbox Setup</button>
        </div>
      </header>
      <hr class="header-rule" />

      <div class="status-banner" id="status-banner">
        <div id="status-text">Loading local WALT Mail workspace...</div>
        <div class="status-meta" id="status-meta"></div>
      </div>

      <!-- VIEW 1: BUCKETIZED DASHBOARD -->
      <section class="view active" id="view-buckets">
        <form class="keyword-bar" id="keyword-bar-form">
          <div class="keyword-bar-head">
            <h2 id="keyword-bar-title">Add Keyword Bucket</h2>
            <div style="display:flex;gap:8px;align-items:center;">
              <input type="hidden" id="edit-rule-id" value="" />
              <button type="button" class="btn dark small" id="btn-cancel-edit" style="display:none;">Cancel Edit</button>
            </div>
          </div>
          <div class="keyword-grid">
            <div class="field-group">
              <label for="rule-name">Bucket Name</label>
              <input id="rule-name" type="text" placeholder="e.g. Urgent Leads, Receipts" required />
            </div>
            <div class="field-group">
              <label for="rule-keywords">Keywords (comma-separated)</label>
              <input id="rule-keywords" type="text" placeholder="quote, estimate, invoice, callback" />
            </div>
            <div class="field-group">
              <label for="rule-mode">Match Mode</label>
              <select id="rule-mode">
                <option value="any">ANY keyword</option>
                <option value="all">ALL keywords</option>
              </select>
            </div>
            <div class="field-group">
              <label for="rule-sender">Sender Filter (optional)</label>
              <input id="rule-sender" type="text" placeholder="@stripe.com, boss@acme.com" />
            </div>
            <div class="field-group">
              <button type="submit" class="btn dark" id="btn-save-rule">Add Bucket</button>
            </div>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:10px;">
            <div class="field-group">
              <label for="rule-exclude">Exclude Keywords (optional)</label>
              <input id="rule-exclude" type="text" placeholder="unsubscribe, newsletter" />
            </div>
            <div class="field-group">
              <label for="rule-search-in">Search In</label>
              <select id="rule-search-in">
                <option value="both">Subject + Body</option>
                <option value="subject">Subject Only</option>
                <option value="body">Body Only</option>
              </select>
            </div>
            <div class="field-group">
              <label for="rule-color">Column Accent</label>
              <select id="rule-color">
                <option value="teal">Teal (Default)</option>
                <option value="crimson">Crimson (Priority)</option>
                <option value="amber">Amber (Orders / Alerts)</option>
                <option value="slate">Slate (Archive / General)</option>
              </select>
            </div>
          </div>
        </form>

        <div class="toolbar">
          <div class="toolbar-left">
            <input class="search-input" id="search-input" type="search" placeholder="Search emails by subject, sender, or text..." />
            <label class="toggle-label">
              <input type="checkbox" id="unread-only" />
              <span>Unread only</span>
            </label>
          </div>
          <div class="status-meta" id="totals-summary"></div>
        </div>

        <div class="buckets-grid" id="buckets-grid"></div>
      </section>

      <!-- VIEW 2: MAILBOX SETUP & PROVIDER PRESETS -->
      <section class="view" id="view-setup">
        <div class="panel">
          <h2>Mailbox Connection &amp; Provider Presets</h2>
          <form id="setup-form">
            <div class="setup-grid">
              <div class="field-group dark-field">
                <label for="provider-select">Email Provider Preset</label>
                <select id="provider-select"></select>
              </div>
              <div class="field-group dark-field">
                <label for="imap-user">Email Address / Username</label>
                <input id="imap-user" type="email" placeholder="you@gmail.com" required />
              </div>
              <div class="field-group dark-field">
                <label for="imap-password">App Password <span id="pw-saved-hint" style="color:#7ef9f4;"></span></label>
                <input id="imap-password" type="password" placeholder="Paste 16-character App Password" autocomplete="new-password" />
              </div>
              <div class="field-group dark-field">
                <label for="imap-host">IMAP Server Host</label>
                <input id="imap-host" type="text" placeholder="imap.gmail.com" required />
              </div>
              <div class="field-group dark-field">
                <label for="imap-port">IMAP Port (SSL)</label>
                <input id="imap-port" type="number" min="1" max="65535" value="993" required />
              </div>
              <div class="field-group dark-field">
                <label for="imap-folder">Mailbox Folder</label>
                <input id="imap-folder" type="text" value="INBOX" required />
              </div>
              <div class="field-group dark-field">
                <label for="max-fetch">Recent Emails to Scan per Refresh</label>
                <input id="max-fetch" type="number" min="10" max="500" value="150" />
              </div>
              <div class="field-group dark-field">
                <label for="poll-interval">Auto-Refresh Interval (seconds)</label>
                <input id="poll-interval" type="number" min="30" max="3600" value="300" />
              </div>
            </div>

            <div class="helper-box" id="app-password-helper">
              <h3 id="helper-title">How to get an App Password</h3>
              <ol id="helper-steps"></ol>
              <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
                <a id="helper-link" class="helper-link" href="#" target="_blank" rel="noopener noreferrer">Open Provider App Password Page</a>
                <span id="helper-notes" style="font-size:12px;color:#d1d5db;"></span>
              </div>
            </div>

            <div style="display:flex;gap:10px;margin-top:16px;flex-wrap:wrap;">
              <button type="button" class="btn dark" id="btn-test-imap">Test Connection</button>
              <button type="submit" class="btn">Save Settings</button>
              <button type="button" class="btn crimson" id="btn-save-and-sync">Save &amp; Refresh Inbox Now</button>
            </div>
            <div id="setup-result" style="margin-top:12px;font-size:13px;"></div>
          </form>
        </div>
      </section>

      <!-- VIEW 3: RAW LOCAL RULES.JSON EDITOR -->
      <section class="view" id="view-rules">
        <div class="panel">
          <h2>Local JSON Rule Engine (rules.json)</h2>
          <p style="margin-top:0;font-size:13px;color:#d1d5db;">
            Every bucket is stored locally in <code id="rules-path-label">rules.json</code>. Saving automatically re-classifies all synced emails across your buckets.
          </p>
          <textarea class="json-editor" id="rules-json-editor" spellcheck="false"></textarea>
          <div style="display:flex;gap:10px;margin-top:12px;flex-wrap:wrap;">
            <button type="button" class="btn" id="btn-save-json">Save rules.json &amp; Reclassify</button>
            <button type="button" class="btn dark" id="btn-format-json">Format JSON</button>
          </div>
          <div id="rules-json-status" style="margin-top:10px;font-size:13px;"></div>
        </div>
      </section>
    </div>
  </div>

  <!-- Safe Plain-Text Message Reader Modal -->
  <div class="modal-backdrop" id="reader-modal" role="dialog" aria-modal="true">
    <div class="modal-card">
      <div class="modal-head">
        <h3 id="reader-subject">Message</h3>
        <button type="button" class="btn dark small" id="btn-close-reader">Close</button>
      </div>
      <div class="modal-meta">
        <div id="reader-from"></div>
        <div id="reader-date" style="font-family:var(--font-mono);"></div>
      </div>
      <div class="modal-body" id="reader-body"></div>
      <div class="modal-foot">
        <button type="button" class="btn dark small" id="btn-toggle-read">Mark Unread</button>
        <button type="button" class="btn small" id="btn-close-reader-foot">Done</button>
      </div>
    </div>
  </div>

  <script>
    const state = {
      presets: [],
      settings: null,
      rules: [],
      dashboard: null,
      syncState: null,
      activeMessage: null,
      searchTimer: null,
    };

    const $ = (id) => document.getElementById(id);

    async function api(path, opts = {}) {
      const headers = Object.assign(
        { "X-Requested-With": "WALT-Mail" },
        opts.body ? { "Content-Type": "application/json" } : {},
        opts.headers || {}
      );
      const res = await fetch(path, Object.assign({}, opts, { headers }));
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.error || data.message || ("HTTP " + res.status));
      }
      return data;
    }

    function setBanner(msg, isError = false, meta = "") {
      const b = $("status-banner");
      b.classList.toggle("error", Boolean(isError));
      $("status-text").textContent = msg;
      if (meta !== null) $("status-meta").textContent = meta;
    }

    function switchView(viewId) {
      document.querySelectorAll(".view").forEach((el) => el.classList.remove("active"));
      document.querySelectorAll(".nav-btn").forEach((el) => el.classList.remove("active"));
      const target = $("view-" + viewId);
      const btn = $("nav-" + viewId);
      if (target) target.classList.add("active");
      if (btn) btn.classList.add("active");
    }

    function renderProviderHelper(presetId) {
      const p = state.presets.find((x) => x.id === presetId) || state.presets[0];
      if (!p) return;
      $("helper-title").textContent = "App Password Guide — " + p.label;
      const ol = $("helper-steps");
      ol.textContent = "";
      (p.steps || []).forEach((s) => {
        const li = document.createElement("li");
        li.textContent = s;
        ol.appendChild(li);
      });
      const link = $("helper-link");
      if (p.app_password_url) {
        link.href = p.app_password_url;
        link.textContent = p.app_password_label || "Open App Password Settings";
        link.style.display = "inline-block";
      } else {
        link.style.display = "none";
      }
      $("helper-notes").textContent = p.notes || "";
      $("imap-user").placeholder = p.username_hint || "you@example.com";
    }

    function applyPresetToFields(presetId) {
      const p = state.presets.find((x) => x.id === presetId);
      if (!p) return;
      if (p.imap_host) $("imap-host").value = p.imap_host;
      $("imap-port").value = String(p.imap_port || 993);
      $("imap-folder").value = p.default_folder || "INBOX";
      renderProviderHelper(presetId);
    }

    function populateSetupForm() {
      const sel = $("provider-select");
      sel.textContent = "";
      state.presets.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.id;
        opt.textContent = p.label + (p.imap_host ? " (" + p.imap_host + ")" : "");
        sel.appendChild(opt);
      });
      if (state.settings) {
        sel.value = state.settings.provider || "gmail";
        $("imap-user").value = state.settings.imap_user || "";
        $("imap-host").value = state.settings.imap_host || "";
        $("imap-port").value = String(state.settings.imap_port || 993);
        $("imap-folder").value = state.settings.imap_folder || "INBOX";
        $("max-fetch").value = String(state.settings.max_fetch || 150);
        $("poll-interval").value = String(state.settings.poll_interval_sec || 300);
        $("pw-saved-hint").textContent = state.settings.has_password ? "(saved securely on disk — leave blank to keep)" : "(not set yet)";
        renderProviderHelper(sel.value);
      }
    }

    function startEditRule(rule) {
      $("edit-rule-id").value = rule.id;
      $("keyword-bar-title").textContent = "Edit Bucket: " + rule.name;
      $("btn-save-rule").textContent = "Save Bucket";
      $("btn-cancel-edit").style.display = "inline-block";
      $("rule-name").value = rule.name || "";
      $("rule-keywords").value = (rule.keywords || []).join(", ");
      $("rule-mode").value = rule.match_mode || "any";
      $("rule-sender").value = rule.sender_filter || "";
      $("rule-exclude").value = (rule.exclude_keywords || []).join(", ");
      $("rule-search-in").value = rule.search_in || "both";
      $("rule-color").value = rule.color || "teal";
      $("rule-name").focus();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    function resetRuleForm() {
      $("edit-rule-id").value = "";
      $("keyword-bar-title").textContent = "Add Keyword Bucket";
      $("btn-save-rule").textContent = "Add Bucket";
      $("btn-cancel-edit").style.display = "none";
      $("keyword-bar-form").reset();
      $("rule-mode").value = "any";
      $("rule-search-in").value = "both";
      $("rule-color").value = "teal";
    }

    function formatShortDate(iso) {
      if (!iso) return "";
      return iso.replace("T", " ").replace("Z", "").slice(0, 16);
    }

    function renderBuckets() {
      const grid = $("buckets-grid");
      grid.textContent = "";
      const dash = state.dashboard;
      if (!dash) return;

      $("nav-unread-count").textContent = String(dash.total_unread || 0);
      $("totals-summary").textContent =
        `${dash.total_messages} synced emails · ${dash.total_unread} unread · ${state.rules.length} active rules`;

      (dash.buckets || []).forEach((bucket) => {
        const col = document.createElement("article");
        col.className = "bucket-col accent-" + (bucket.color || "teal");

        const head = document.createElement("div");
        head.className = "bucket-head";

        const top = document.createElement("div");
        top.className = "bucket-head-top";

        const title = document.createElement("h3");
        title.className = "bucket-name";
        title.textContent = bucket.name;

        const badge = document.createElement("span");
        badge.className = "unread-badge" + (bucket.unread_count === 0 ? " zero" : "");
        badge.textContent = bucket.unread_count + " unread";

        top.appendChild(title);
        top.appendChild(badge);
        head.appendChild(top);

        const meta = document.createElement("div");
        meta.className = "bucket-meta";
        const parts = [];
        parts.push(bucket.total_count + " total");
        if (!bucket.system) {
          parts.push("Match " + String(bucket.match_mode || "any").toUpperCase());
          if (bucket.keywords && bucket.keywords.length) {
            parts.push("Keywords: " + bucket.keywords.join(", "));
          }
          if (bucket.sender_filter) {
            parts.push("Sender: " + bucket.sender_filter);
          }
        } else {
          parts.push("Emails not matching any custom bucket");
        }
        meta.textContent = parts.join(" · ");
        head.appendChild(meta);

        const acts = document.createElement("div");
        acts.className = "bucket-actions";

        if (bucket.unread_count > 0) {
          const markBtn = document.createElement("button");
          markBtn.type = "button";
          markBtn.className = "btn dark small";
          markBtn.textContent = "Mark All Read";
          markBtn.onclick = async () => {
            await api("/api/buckets/" + encodeURIComponent(bucket.id) + "/read", { method: "POST" });
            await refreshState();
          };
          acts.appendChild(markBtn);
        }

        if (!bucket.system) {
          const editBtn = document.createElement("button");
          editBtn.type = "button";
          editBtn.className = "btn dark small";
          editBtn.textContent = "Edit Keywords";
          editBtn.onclick = () => startEditRule(bucket);
          acts.appendChild(editBtn);

          const delBtn = document.createElement("button");
          delBtn.type = "button";
          delBtn.className = "btn dark small";
          delBtn.textContent = "Delete";
          delBtn.onclick = async () => {
            if (!window.confirm("Delete bucket '" + bucket.name + "'? Emails remain stored locally.")) return;
            await api("/api/rules/" + encodeURIComponent(bucket.id), { method: "DELETE" });
            if ($("edit-rule-id").value === bucket.id) resetRuleForm();
            await refreshState();
          };
          acts.appendChild(delBtn);
        }

        if (acts.childNodes.length) head.appendChild(acts);
        col.appendChild(head);

        const body = document.createElement("div");
        body.className = "bucket-body";

        if (!bucket.messages || !bucket.messages.length) {
          const empty = document.createElement("div");
          empty.className = "bucket-empty";
          empty.textContent = bucket.total_count > 0 ? "No emails match your current search/filter." : "No matching emails in this bucket yet.";
          body.appendChild(empty);
        } else {
          bucket.messages.forEach((m) => {
            const card = document.createElement("div");
            card.className = "mail-card" + (m.is_read ? "" : " unread");
            card.onclick = () => openMessageReader(m.id);

            const mtop = document.createElement("div");
            mtop.className = "mail-top";
            const sender = document.createElement("span");
            sender.className = "mail-sender";
            sender.textContent = m.sender_name || m.sender_email || "Unknown";
            const dt = document.createElement("span");
            dt.className = "mail-date";
            dt.textContent = formatShortDate(m.received_at);
            mtop.appendChild(sender);
            mtop.appendChild(dt);

            const subj = document.createElement("div");
            subj.className = "mail-subject";
            subj.textContent = (m.is_read ? "" : "[UNREAD] ") + (m.subject || "(No subject)");

            const snip = document.createElement("div");
            snip.className = "mail-snippet";
            snip.textContent = m.snippet || "";

            card.appendChild(mtop);
            card.appendChild(subj);
            card.appendChild(snip);

            if (m.matched_keywords && m.matched_keywords.length) {
              const hits = document.createElement("div");
              hits.className = "mail-hits";
              hits.textContent = "Matched: " + m.matched_keywords.join(", ");
              card.appendChild(hits);
            }
            body.appendChild(card);
          });
        }

        col.appendChild(body);
        grid.appendChild(col);
      });
    }

    async function openMessageReader(msgId) {
      const msg = await api("/api/messages/" + encodeURIComponent(msgId));
      state.activeMessage = msg;
      $("reader-subject").textContent = msg.subject || "(No subject)";
      $("reader-from").textContent = "From: " + (msg.sender_name ? msg.sender_name + " <" + msg.sender_email + ">" : msg.sender_email);
      $("reader-date").textContent = formatShortDate(msg.received_at);
      $("reader-body").textContent = msg.body_text || "(Empty message body)";
      $("btn-toggle-read").textContent = msg.is_read ? "Mark Unread" : "Mark Read";
      $("reader-modal").classList.add("open");
      if (!msg.is_read) {
        await api("/api/messages/" + encodeURIComponent(msgId) + "/read", {
          method: "POST",
          body: JSON.stringify({ is_read: true }),
        });
        state.activeMessage.is_read = true;
        $("btn-toggle-read").textContent = "Mark Unread";
        await refreshState();
      }
    }

    async function refreshState() {
      const q = encodeURIComponent($("search-input").value || "");
      const unread = $("unread-only").checked ? "1" : "0";
      const data = await api(`/api/state?q=${q}&unread=${unread}`);
      state.presets = data.presets || [];
      state.settings = data.settings || {};
      state.rules = data.rules || [];
      state.dashboard = data.dashboard || {};
      state.syncState = data.sync_state || {};
      $("rules-path-label").textContent = data.rules_path || "rules.json";
      $("rules-json-editor").value = JSON.stringify({ schema_version: 1, rules: state.rules }, null, 2);
      populateSetupForm();
      renderBuckets();

      if (state.syncState.last_error) {
        setBanner("Sync error: " + state.syncState.last_error, true, "Last checked: " + formatShortDate(state.syncState.last_sync_at));
      } else if (state.settings.imap_user && state.settings.has_password) {
        const last = state.syncState.last_sync_at ? "Last refresh: " + formatShortDate(state.syncState.last_sync_at) : "Ready to refresh";
        setBanner("Connected mailbox: " + state.settings.imap_user + " (" + state.settings.imap_host + ")", false, last);
      } else {
        setBanner("No mailbox connected yet — open Mailbox Setup to pick Gmail, Yahoo, Outlook, or GMX and paste an App Password.", false, "Local offline mode");
      }
    }

    async function triggerRefresh() {
      const btn = $("btn-refresh");
      btn.disabled = true;
      btn.textContent = "Refreshing...";
      try {
        const res = await api("/api/sync", { method: "POST" });
        setBanner(res.message || "Refresh complete.", !res.ok, "Imported: " + (res.imported || 0));
        await refreshState();
      } catch (err) {
        setBanner("Refresh failed: " + err.message, true, "");
      } finally {
        btn.disabled = false;
        btn.textContent = "Refresh Inbox";
      }
    }

    function collectSetupPayload() {
      return {
        provider: $("provider-select").value,
        imap_user: $("imap-user").value.trim(),
        app_password: $("imap-password").value.trim() || undefined,
        imap_host: $("imap-host").value.trim(),
        imap_port: Number($("imap-port").value || 993),
        imap_folder: $("imap-folder").value.trim() || "INBOX",
        max_fetch: Number($("max-fetch").value || 150),
        poll_interval_sec: Number($("poll-interval").value || 300),
      };
    }

    // Event bindings
    document.querySelectorAll(".nav-btn").forEach((b) => {
      b.addEventListener("click", () => switchView(b.dataset.view));
    });
    $("btn-open-setup").addEventListener("click", () => switchView("setup"));
    $("btn-refresh").addEventListener("click", triggerRefresh);
    $("provider-select").addEventListener("change", (e) => applyPresetToFields(e.target.value));
    $("btn-cancel-edit").addEventListener("click", resetRuleForm);

    $("search-input").addEventListener("input", () => {
      clearTimeout(state.searchTimer);
      state.searchTimer = setTimeout(refreshState, 200);
    });
    $("unread-only").addEventListener("change", refreshState);

    $("keyword-bar-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const editId = $("edit-rule-id").value.trim();
      const payload = {
        name: $("rule-name").value.trim(),
        keywords: $("rule-keywords").value,
        match_mode: $("rule-mode").value,
        sender_filter: $("rule-sender").value.trim(),
        exclude_keywords: $("rule-exclude").value,
        search_in: $("rule-search-in").value,
        color: $("rule-color").value,
        enabled: true,
      };
      try {
        if (editId) {
          await api("/api/rules/" + encodeURIComponent(editId), { method: "PUT", body: JSON.stringify(payload) });
          setBanner("Updated bucket '" + payload.name + "' and re-classified messages.", false, "");
        } else {
          await api("/api/rules", { method: "POST", body: JSON.stringify(payload) });
          setBanner("Added bucket '" + payload.name + "' and re-classified messages.", false, "");
        }
        resetRuleForm();
        await refreshState();
      } catch (err) {
        setBanner("Bucket error: " + err.message, true, "");
      }
    });

    $("btn-test-imap").addEventListener("click", async () => {
      $("setup-result").textContent = "Testing IMAP4-SSL login...";
      try {
        const res = await api("/api/settings/test", { method: "POST", body: JSON.stringify(collectSetupPayload()) });
        $("setup-result").textContent = (res.ok ? "OK: " : "Failed: ") + res.message;
      } catch (err) {
        $("setup-result").textContent = "Error: " + err.message;
      }
    });

    $("setup-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await api("/api/settings", { method: "POST", body: JSON.stringify(collectSetupPayload()) });
        $("imap-password").value = "";
        $("setup-result").textContent = "Settings saved securely.";
        await refreshState();
      } catch (err) {
        $("setup-result").textContent = "Save failed: " + err.message;
      }
    });

    $("btn-save-and-sync").addEventListener("click", async () => {
      try {
        await api("/api/settings", { method: "POST", body: JSON.stringify(collectSetupPayload()) });
        $("imap-password").value = "";
        switchView("buckets");
        await triggerRefresh();
      } catch (err) {
        $("setup-result").textContent = "Save failed: " + err.message;
      }
    });

    $("btn-format-json").addEventListener("click", () => {
      try {
        const parsed = JSON.parse($("rules-json-editor").value);
        $("rules-json-editor").value = JSON.stringify(parsed, null, 2);
        $("rules-json-status").textContent = "JSON formatted.";
      } catch (err) {
        $("rules-json-status").textContent = "Invalid JSON: " + err.message;
      }
    });

    $("btn-save-json").addEventListener("click", async () => {
      try {
        const parsed = JSON.parse($("rules-json-editor").value);
        const rulesArr = Array.isArray(parsed) ? parsed : parsed.rules;
        if (!Array.isArray(rulesArr)) throw new Error("Expected a JSON array or {\"rules\": [...]}");
        await api("/api/rules/bulk", { method: "PUT", body: JSON.stringify({ rules: rulesArr }) });
        $("rules-json-status").textContent = "Saved rules.json and re-classified all emails.";
        await refreshState();
      } catch (err) {
        $("rules-json-status").textContent = "Error: " + err.message;
      }
    });

    const closeModal = () => $("reader-modal").classList.remove("open");
    $("btn-close-reader").addEventListener("click", closeModal);
    $("btn-close-reader-foot").addEventListener("click", closeModal);
    $("reader-modal").addEventListener("click", (e) => { if (e.target === $("reader-modal")) closeModal(); });
    $("btn-toggle-read").addEventListener("click", async () => {
      if (!state.activeMessage) return;
      const nextRead = !state.activeMessage.is_read;
      await api("/api/messages/" + encodeURIComponent(state.activeMessage.id) + "/read", {
        method: "POST",
        body: JSON.stringify({ is_read: nextRead }),
      });
      state.activeMessage.is_read = nextRead;
      $("btn-toggle-read").textContent = nextRead ? "Mark Unread" : "Mark Read";
      await refreshState();
    });

    refreshState().catch((err) => setBanner("Failed to load WALT Mail: " + err.message, true, ""));
  </script>
</body>
</html>
"""
