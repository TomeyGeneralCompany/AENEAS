/* Native KaiOS IMAP4-SSL Client over navigator.mozTCPSocket (TLS port 993) */
(function (global) {
  "use strict";

  function isBlockedHost(host) {
    var h = String(host || "").trim().toLowerCase();
    if (!h || h.indexOf(" ") !== -1) return true;
    if (h === "localhost" || h === "::1" || h.indexOf("127.") === 0 || h.indexOf("10.") === 0 || h.indexOf("192.168.") === 0 || h.indexOf("169.254.") === 0) {
      return true;
    }
    if (/^172\.(1[6-9]|2\d|3[01])\./.test(h)) return true;
    return false;
  }

  function quote(v) {
    return '"' + String(v || "").replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"';
  }

  function stripHtml(raw) {
    return String(raw || "")
      .replace(/<(script|style)[^>]*>[\s\S]*?<\/(script|style)>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/&nbsp;/g, " ")
      .replace(/&amp;/g, "&")
      .replace(/&lt;/g, "<")
      .replace(/&gt;/g, ">")
      .replace(/\s+/g, " ")
      .trim();
  }

  function parseHeader(text, name) {
    var unfolded = text.replace(/\r?\n[ \t]+/g, " ");
    var re = new RegExp("^" + name + ":\\s*(.*)$", "im");
    var m = unfolded.match(re);
    return m ? m[1].trim() : "";
  }

  function syncMailbox(cfg, onDone, onError) {
    if (isBlockedHost(cfg.host)) {
      onError("Blocked private or invalid IMAP server address.");
      return;
    }
    if (!navigator.mozTCPSocket) {
      onError("KaiOS tcp-socket permission is required on device.");
      return;
    }

    var socket = navigator.mozTCPSocket.open(cfg.host.trim(), Number(cfg.port) || 993, {
      useSecureTransport: true,
      binaryType: "string"
    });

    var buffer = "";
    var queue = [];
    var current = null;
    var tagSeq = 1;
    var fetchedMessages = [];

    function send(cmd, cb) {
      var tag = "K" + (tagSeq++);
      queue.push({ tag: tag, cmd: cmd, cb: cb, lines: [] });
      flush();
    }

    function flush() {
      if (current || queue.length === 0) return;
      current = queue.shift();
      socket.send(current.tag + " " + current.cmd + "\r\n");
    }

    function processLines() {
      var idx;
      while ((idx = buffer.indexOf("\r\n")) !== -1) {
        var line = buffer.slice(0, idx);
        buffer = buffer.slice(idx + 2);
        if (!current) continue;
        current.lines.push(line);
        if (line.indexOf(current.tag + " ") === 0) {
          var ok = line.toUpperCase().indexOf(current.tag + " OK") === 0;
          var finished = current;
          current = null;
          finished.cb(ok, finished.lines);
          flush();
        }
      }
    }

    socket.onopen = function () {
      send("LOGIN " + quote(cfg.username) + " " + quote(cfg.password), function (ok) {
        if (!ok) {
          socket.close();
          onError("Sign-in failed. Check your email and 16-letter App Password.");
          return;
        }
        send("EXAMINE " + quote(cfg.folder || "INBOX"), function (selOk) {
          if (!selOk) {
            socket.close();
            onError("Could not open INBOX.");
            return;
          }
          send("UID SEARCH ALL", function (srchOk, srchLines) {
            if (!srchOk) {
              socket.close();
              onError("Could not list emails.");
              return;
            }
            var uids = [];
            for (var i = 0; i < srchLines.length; i++) {
              if (srchLines[i].indexOf("* SEARCH") === 0) {
                var parts = srchLines[i].slice(8).trim().split(/\s+/);
                for (var j = 0; j < parts.length; j++) {
                  if (/^\d+$/.test(parts[j])) uids.push(parts[j]);
                }
              }
            }
            var recent = uids.slice(-20).reverse();
            if (recent.length === 0) {
              send("LOGOUT", function () { socket.close(); onDone([]); });
              return;
            }
            var remaining = recent.length;
            recent.forEach(function (uid) {
              send("UID FETCH " + uid + " (FLAGS BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)] BODY.PEEK[TEXT]<0.2048>)", function (fOk, fLines) {
                if (fOk) {
                  var joined = fLines.join("\n");
                  var isRead = /\\Seen\b/i.test(joined);
                  var subj = parseHeader(joined, "Subject") || "(No subject)";
                  var from = parseHeader(joined, "From");
                  var dt = parseHeader(joined, "Date").slice(0, 16);
                  var em = from.match(/<([^>]+)>/);
                  var senderEmail = em ? em[1].trim() : from.trim();
                  var senderName = em ? from.slice(0, em.index).replace(/"/g, "").trim() : "";
                  var bodyIdx = joined.indexOf("\n\n");
                  var body = stripHtml(bodyIdx > 0 ? joined.slice(bodyIdx + 2) : "").slice(0, 1200);
                  fetchedMessages.push({
                    id: "uid-" + uid,
                    uid: uid,
                    subject: subj,
                    sender_name: senderName,
                    sender_email: senderEmail,
                    received_at: dt,
                    snippet: body.slice(0, 110),
                    body_text: body,
                    is_read: isRead
                  });
                }
                remaining--;
                if (remaining === 0) {
                  send("LOGOUT", function () {
                    socket.close();
                    onDone(fetchedMessages);
                  });
                }
              });
            });
          });
        });
      });
    };

    socket.ondata = function (evt) {
      buffer += String(evt.data || "");
      processLines();
    };

    socket.onerror = function (err) {
      onError("Network error: " + (err && err.name ? err.name : "Check Wi-Fi or data."));
    };
  }

  global.AeneasImap = { syncMailbox: syncMailbox };
})(window);
