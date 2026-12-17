/* AENEAS KaiOS D-Pad & Softkey Controller */
(function () {
  "use strict";

  var RULES_KEY = "aeneas_kaios_rules_v1";
  var CFG_KEY = "aeneas_kaios_cfg_v1";
  var MSGS_KEY = "aeneas_kaios_msgs_v1";

  var screen = document.getElementById("screen");
  var hdrTitle = document.getElementById("hdr-title");
  var statusBar = document.getElementById("status-bar");
  var skLeft = document.getElementById("sk-left");
  var skCenter = document.getElementById("sk-center");
  var skRight = document.getElementById("sk-right");

  function loadJson(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }

  var rules = loadJson(RULES_KEY, AeneasEngine.DEFAULT_RULES);
  var cfg = loadJson(CFG_KEY, { provider: "gmail", host: "imap.gmail.com", port: 993, folder: "INBOX", username: "", password: "" });
  var messages = loadJson(MSGS_KEY, []);

  var licStatus = AeneasLicense.getStatus();
  var view = !licStatus.ok ? "license" : (cfg.username && cfg.password ? "buckets" : "pick_provider");
  var activeBucketId = null;
  var activeMessage = null;
  var focusIdx = 0;
  var focusables = [];

  function setStatus(msg) {
    if (!msg) {
      statusBar.classList.add("hidden");
      screen.classList.remove("with-status");
    } else {
      statusBar.textContent = msg;
      statusBar.classList.remove("hidden");
      screen.classList.add("with-status");
    }
  }

  function setSoftkeys(l, c, r) {
    skLeft.textContent = l || "";
    skCenter.textContent = c || "";
    skRight.textContent = r || "";
  }

  function applyFocus() {
    for (var i = 0; i < focusables.length; i++) {
      var el = focusables[i];
      if (i === focusIdx) {
        el.classList.add("focused");
        if (el.tagName === "INPUT") el.focus();
        el.scrollIntoView({ block: "nearest" });
      } else {
        el.classList.remove("focused");
      }
    }
  }

  function getBucketMessages(rule) {
    var out = [];
    for (var i = 0; i < messages.length; i++) {
      if (AeneasEngine.matchRule(messages[i], rule)) out.push(messages[i]);
    }
    return out;
  }

  function render() {
    screen.textContent = "";
    focusables = [];
    focusIdx = 0;

    if (view === "license") {
      licStatus = AeneasLicense.getStatus();
      hdrTitle.textContent = "AENEAS License";
      setSoftkeys(licStatus.ok ? "Inbox" : "", "ACTIVATE", "");
      var info = document.createElement("div");
      info.className = "guide";
      info.textContent = (licStatus.ok ? ("ACTIVATED (" + licStatus.licensee + ")") : ("LOCKED: " + licStatus.reason)) +
        "\nDevice ID: " + licStatus.machine_id +
        "\nBuy key: " + licStatus.purchase_url;
      screen.appendChild(info);
      var lbk = document.createElement("label"); lbk.textContent = "Gumroad License Key";
      var inpk = document.createElement("input"); inpk.id = "k-license"; inpk.type = "text"; inpk.placeholder = "XXXXXXXX-XXXXXXXX-...";
      screen.appendChild(lbk); screen.appendChild(inpk);
      focusables.push(inpk);
    } else if (view === "pick_provider") {
      hdrTitle.textContent = "1. Pick Email";
      setSoftkeys("Inbox", "SELECT", "");
      AeneasEngine.PRESETS.forEach(function (p) {
        var div = document.createElement("div");
        div.className = "item";
        var t = document.createElement("div"); t.className = "title"; t.textContent = p.label;
        var m = document.createElement("div"); m.className = "muted"; m.textContent = p.hint;
        div.appendChild(t); div.appendChild(m);
        div.dataset.action = "provider:" + p.id;
        screen.appendChild(div);
        focusables.push(div);
      });
    } else if (view === "guide") {
      var preset = AeneasEngine.PRESETS.filter(function (p) { return p.id === cfg.provider; })[0] || AeneasEngine.PRESETS[0];
      hdrTitle.textContent = "2. " + preset.label + " Code";
      setSoftkeys("Back", "NEXT", "");
      var g = document.createElement("div");
      g.className = "guide";
      g.textContent = preset.steps;
      screen.appendChild(g);
    } else if (view === "login") {
      hdrTitle.textContent = "3. Sign In";
      setSoftkeys("Back", "CONNECT", "");
      var fields = [
        { id: "k-email", label: "Email Address", type: "email", val: cfg.username },
        { id: "k-pass", label: "16-Letter App Password", type: "password", val: cfg.password },
        { id: "k-host", label: "IMAP Server", type: "text", val: cfg.host }
      ];
      fields.forEach(function (f) {
        var lb = document.createElement("label"); lb.textContent = f.label;
        var inp = document.createElement("input"); inp.id = f.id; inp.type = f.type; inp.value = f.val || "";
        screen.appendChild(lb); screen.appendChild(inp);
        focusables.push(inp);
      });
    } else if (view === "buckets") {
      hdrTitle.textContent = "AENEAS Buckets";
      setSoftkeys("Setup", "OPEN", "Check Mail");
      rules.forEach(function (r) {
        var list = getBucketMessages(r);
        var unread = list.filter(function (m) { return !m.is_read; }).length;
        var div = document.createElement("div");
        div.className = "item";
        var row = document.createElement("div"); row.className = "row";
        var t = document.createElement("span"); t.className = "title"; t.textContent = r.name;
        var b = document.createElement("span"); b.className = "badge" + (unread === 0 ? " zero" : ""); b.textContent = unread + " new";
        row.appendChild(t); row.appendChild(b);
        var kw = document.createElement("div"); kw.className = "muted"; kw.textContent = (r.keywords || []).join(", ");
        div.appendChild(row); div.appendChild(kw);
        div.dataset.action = "bucket:" + r.id;
        screen.appendChild(div);
        focusables.push(div);
      });
      var addDiv = document.createElement("div");
      addDiv.className = "item";
      var at = document.createElement("div"); at.className = "title"; at.textContent = "+ Add New Bucket";
      addDiv.appendChild(at);
      addDiv.dataset.action = "add_bucket";
      screen.appendChild(addDiv);
      focusables.push(addDiv);
    } else if (view === "add_bucket") {
      hdrTitle.textContent = "New Bucket";
      setSoftkeys("Cancel", "SAVE", "");
      var lb1 = document.createElement("label"); lb1.textContent = "Bucket Name";
      var i1 = document.createElement("input"); i1.id = "b-name"; i1.placeholder = "Bills";
      var lb2 = document.createElement("label"); lb2.textContent = "Words (comma separated)";
      var i2 = document.createElement("input"); i2.id = "b-kw"; i2.placeholder = "invoice, receipt";
      screen.appendChild(lb1); screen.appendChild(i1);
      screen.appendChild(lb2); screen.appendChild(i2);
      focusables.push(i1, i2);
    } else if (view === "messages") {
      var rule = rules.filter(function (r) { return r.id === activeBucketId; })[0];
      hdrTitle.textContent = rule ? rule.name : "Messages";
      setSoftkeys("Back", "READ", "Check Mail");
      var msgs = rule ? getBucketMessages(rule) : [];
      if (msgs.length === 0) {
        var emp = document.createElement("div"); emp.className = "guide"; emp.textContent = "No emails in this bucket yet. Press Right Softkey to check mail.";
        screen.appendChild(emp);
      } else {
        msgs.forEach(function (m) {
          var div = document.createElement("div"); div.className = "item";
          var t = document.createElement("div"); t.className = "title"; t.textContent = (m.is_read ? "" : "* ") + m.subject;
          var s = document.createElement("div"); s.className = "muted"; s.textContent = (m.sender_name || m.sender_email) + " " + m.received_at;
          div.appendChild(t); div.appendChild(s);
          div.dataset.action = "msg:" + m.id;
          screen.appendChild(div);
          focusables.push(div);
        });
      }
    } else if (view === "reader" && activeMessage) {
      hdrTitle.textContent = activeMessage.sender_name || activeMessage.sender_email || "Email";
      setSoftkeys("Back", "", "");
      var box = document.createElement("div");
      box.className = "guide";
      box.textContent = activeMessage.subject + "\n" + activeMessage.received_at + "\n\n" + (activeMessage.body_text || activeMessage.snippet || "");
      screen.appendChild(box);
    }

    applyFocus();
  }

  function doSync() {
    if (!AeneasLicense.getStatus().ok) { view = "license"; setStatus("Activate AENEAS license first."); render(); return; }
    if (!cfg.username || !cfg.password) {
      setStatus("Connect email first (Setup).");
      return;
    }
    setStatus("Checking mail...");
    AeneasImap.syncMailbox(
      cfg,
      function (fetched) {
        messages = fetched;
        try { localStorage.setItem(MSGS_KEY, JSON.stringify(messages)); } catch (e) {}
        setStatus("Updated: " + messages.length + " emails.");
        render();
      },
      function (err) {
        setStatus(err);
      }
    );
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") {
      if (focusables.length > 0) {
        focusIdx = (focusIdx + 1) % focusables.length;
        applyFocus();
        e.preventDefault();
      }
    } else if (e.key === "ArrowUp") {
      if (focusables.length > 0) {
        focusIdx = (focusIdx - 1 + focusables.length) % focusables.length;
        applyFocus();
        e.preventDefault();
      }
    } else if (e.key === "Enter") {
      if (view === "license") {
        var keyVal = (document.getElementById("k-license").value || "").trim();
        setStatus("Verifying key with Gumroad...");
        AeneasLicense.activateKey(keyVal, function (res) {
          licStatus = res;
          if (!res.ok) {
            setStatus(res.reason || "Invalid license key.");
            render();
            return;
          }
          setStatus("Unlocked! License bound to this phone.");
          view = cfg.username && cfg.password ? "buckets" : "pick_provider";
          render();
        });
        return;
      }
      if (view === "guide") { view = "login"; render(); return; }
      if (view === "login") {
        cfg.username = (document.getElementById("k-email").value || "").trim();
        cfg.password = (document.getElementById("k-pass").value || "").replace(/\s+/g, "");
        cfg.host = (document.getElementById("k-host").value || "").trim();
        try { localStorage.setItem(CFG_KEY, JSON.stringify(cfg)); } catch (err) {}
        view = "buckets";
        render();
        doSync();
        return;
      }
      if (view === "add_bucket") {
        var nm = (document.getElementById("b-name").value || "").trim();
        var kws = AeneasEngine.cleanTerms(document.getElementById("b-kw").value || "");
        if (nm && kws.length > 0) {
          rules.push({ id: "b-" + Date.now(), name: nm, keywords: kws, match_mode: "any", sender_filter: "", exclude_keywords: [], color: "teal", enabled: true });
          try { localStorage.setItem(RULES_KEY, JSON.stringify(rules)); } catch (err) {}
          view = "buckets";
          setStatus("Added bucket " + nm);
          render();
        }
        return;
      }
      var el = focusables[focusIdx];
      if (!el || !el.dataset.action) return;
      var act = el.dataset.action;
      if (act.indexOf("provider:") === 0) {
        var pid = act.slice(9);
        var p = AeneasEngine.PRESETS.filter(function (x) { return x.id === pid; })[0];
        if (p) { cfg.provider = p.id; cfg.host = p.host; cfg.port = p.port; }
        view = "guide";
        render();
      } else if (act === "add_bucket") {
        view = "add_bucket";
        render();
      } else if (act.indexOf("bucket:") === 0) {
        activeBucketId = act.slice(7);
        view = "messages";
        render();
      } else if (act.indexOf("msg:") === 0) {
        var mid = act.slice(4);
        activeMessage = messages.filter(function (m) { return m.id === mid; })[0] || null;
        if (activeMessage) {
          activeMessage.is_read = true;
          try { localStorage.setItem(MSGS_KEY, JSON.stringify(messages)); } catch (err) {}
          view = "reader";
          render();
        }
      }
    } else if (e.key === "SoftLeft" || e.key === "Escape") {
      if (view === "license") { if (AeneasLicense.getStatus().ok) { view = "buckets"; render(); } }
      else if (view === "buckets") { view = "pick_provider"; render(); }
      else if (view === "pick_provider") { view = "buckets"; render(); }
      else if (view === "guide") { view = "pick_provider"; render(); }
      else if (view === "login") { view = "guide"; render(); }
      else if (view === "add_bucket" || view === "messages") { view = "buckets"; render(); }
      else if (view === "reader") { view = "messages"; render(); }
    } else if (e.key === "SoftRight") {
      if (view === "buckets" || view === "messages") doSync();
    }
  });

  render();
})();
