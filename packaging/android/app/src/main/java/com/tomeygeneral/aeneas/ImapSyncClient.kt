package com.tomeygeneral.aeneas

import java.io.BufferedInputStream
import java.io.ByteArrayOutputStream
import java.io.OutputStreamWriter
import java.net.InetAddress
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import javax.net.ssl.HttpsURLConnection
import javax.net.ssl.SSLSocket
import javax.net.ssl.SSLSocketFactory

object ImapSyncClient {
    private fun validateHost(host: String) {
        val clean = host.trim()
        require(clean.isNotEmpty() && !clean.contains(" ") && !clean.contains("\n")) {
            "Enter a valid IMAP server hostname."
        }
        val addrs = InetAddress.getAllByName(clean)
        require(addrs.isNotEmpty()) { "Could not find email server '$clean'." }
        for (addr in addrs) {
            if (addr.isAnyLocalAddress || addr.isLoopbackAddress ||
                addr.isLinkLocalAddress || addr.isSiteLocalAddress || addr.isMulticastAddress
            ) {
                throw IllegalArgumentException(
                    "Blocked private/local IMAP address ($clean) for your security."
                )
            }
        }
    }

    private fun openTlsSocket(host: String, port: Int): SSLSocket {
        validateHost(host)
        val factory = SSLSocketFactory.getDefault() as SSLSocketFactory
        val socket = factory.createSocket(host.trim(), port) as SSLSocket
        socket.soTimeout = 20_000
        socket.startHandshake()
        val hv = HttpsURLConnection.getDefaultHostnameVerifier()
        if (!hv.verify(host.trim(), socket.session)) {
            socket.close()
            throw SecurityException("TLS certificate did not match '$host'.")
        }
        return socket
    }

    private fun readLine(inp: BufferedInputStream): String? {
        val buf = ByteArrayOutputStream()
        var prev = -1
        while (true) {
            val b = inp.read()
            if (b == -1) return if (buf.size() == 0) null else buf.toString("UTF-8")
            if (b == '\n'.code) {
                val bytes = buf.toByteArray()
                val len = if (prev == '\r'.code && bytes.isNotEmpty()) bytes.size - 1 else bytes.size
                return String(bytes, 0, len, Charsets.UTF_8)
            }
            buf.write(b)
            prev = b
        }
    }

    private fun sendCmd(
        tag: String,
        cmd: String,
        writer: OutputStreamWriter,
        inp: BufferedInputStream,
    ): Pair<Boolean, List<String>> {
        writer.write("$tag $cmd\r\n")
        writer.flush()
        val lines = ArrayList<String>()
        while (true) {
            val line = readLine(inp) ?: break
            if (line.startsWith("$tag ")) {
                val ok = line.startsWith("$tag OK", ignoreCase = true)
                lines.add(line)
                return Pair(ok, lines)
            }
            lines.add(line)
        }
        return Pair(false, lines)
    }

    private fun imapQuote(value: String): String =
        "\"" + value.replace("\\", "\\\\").replace("\"", "\\\"") + "\""

    private fun stripHtml(raw: String): String =
        raw.replace(Regex("(?is)<(script|style)[^>]*>.*?</(script|style)>"), " ")
            .replace(Regex("(?s)<[^>]+>"), " ")
            .replace("&nbsp;", " ")
            .replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace(Regex("\\s+"), " ")
            .trim()

    private fun parseHeader(rawHeaders: String, name: String): String {
        val unfolded = rawHeaders.replace(Regex("\\r?\\n[ \\t]+"), " ")
        val regex = Regex("(?im)^${Regex.escape(name)}:\\s*(.*)$")
        return regex.find(unfolded)?.groupValues?.getOrNull(1)?.trim() ?: ""
    }

    fun testLogin(host: String, port: Int, folder: String, username: String, password: String): Result<String> {
        return runCatching {
            openTlsSocket(host, port).use { sock ->
                val inp = BufferedInputStream(sock.inputStream)
                val out = OutputStreamWriter(sock.outputStream, Charsets.UTF_8)
                readLine(inp) // greeting
                val (loginOk, loginLines) = sendCmd("A1", "LOGIN ${imapQuote(username)} ${imapQuote(password)}", out, inp)
                if (!loginOk) {
                    throw IllegalStateException(
                        "Sign-in failed. Make sure you pasted your 16-letter App Password (not your regular password). Server: ${loginLines.lastOrNull() ?: ""}"
                    )
                }
                val (selOk, _) = sendCmd("A2", "EXAMINE ${imapQuote(folder)}", out, inp)
                sendCmd("A3", "LOGOUT", out, inp)
                if (!selOk) throw IllegalStateException("Connected, but folder '$folder' was not found.")
                "Connected to $host ($folder)!"
            }
        }
    }

    fun syncOnce(store: AeneasStore, maxFetch: Int = 35): Result<Int> {
        return runCatching {
            val s = store.getSettingsJson()
            val host = s.optString("imap_host")
            val port = s.optInt("imap_port", 993)
            val folder = s.optString("imap_folder", "INBOX")
            val username = s.optString("imap_username")
            val password = store.getAppPassword()
            require(host.isNotBlank() && username.isNotBlank() && password.isNotBlank()) {
                "Connect your email first using the Connect Email screen."
            }

            var imported = 0
            openTlsSocket(host, port).use { sock ->
                val inp = BufferedInputStream(sock.inputStream)
                val out = OutputStreamWriter(sock.outputStream, Charsets.UTF_8)
                readLine(inp)
                val (loginOk, _) = sendCmd("A1", "LOGIN ${imapQuote(username)} ${imapQuote(password)}", out, inp)
                if (!loginOk) throw IllegalStateException("Could not sign in — check your email and 16-letter App Password.")

                val (selOk, selLines) = sendCmd("A2", "EXAMINE ${imapQuote(folder)}", out, inp)
                if (!selOk) throw IllegalStateException("Could not open folder '$folder'.")
                val uidValidity = selLines.firstNotNullOfOrNull {
                    Regex("UIDVALIDITY\\s+(\\d+)", RegexOption.IGNORE_CASE).find(it)?.groupValues?.get(1)
                } ?: "0"

                val (srchOk, srchLines) = sendCmd("A3", "UID SEARCH ALL", out, inp)
                if (!srchOk) throw IllegalStateException("Could not list messages.")
                val uids = srchLines
                    .filter { it.startsWith("* SEARCH", ignoreCase = true) }
                    .flatMap { it.removePrefix("* SEARCH").trim().split(Regex("\\s+")) }
                    .filter { it.all(Char::isDigit) && it.isNotEmpty() }
                    .takeLast(maxFetch)

                var tagNum = 4
                for (uid in uids) {
                    val tag = "A${tagNum++}"
                    val (fOk, fLines) = sendCmd(
                        tag,
                        "UID FETCH $uid (FLAGS BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)] BODY.PEEK[TEXT]<0.4096>)",
                        out,
                        inp,
                    )
                    if (!fOk) continue
                    val joined = fLines.joinToString("\n")
                    val isRead = Regex("\\\\Seen\\b", RegexOption.IGNORE_CASE).containsMatchIn(joined)
                    val subject = parseHeader(joined, "Subject").ifBlank { "(No subject)" }
                    val fromRaw = parseHeader(joined, "From")
                    val dateRaw = parseHeader(joined, "Date").take(22)
                    val emailMatch = Regex("<([^>]+)>").find(fromRaw)
                    val senderEmail = emailMatch?.groupValues?.get(1)?.trim() ?: fromRaw.trim()
                    val senderName = if (emailMatch != null) {
                        fromRaw.substring(0, emailMatch.range.first).trim().trim('"')
                    } else ""
                    val bodyStart = joined.indexOf("\n\n")
                    val rawBody = if (bodyStart > 0) joined.substring(bodyStart + 2) else ""
                    val cleanBody = stripHtml(rawBody).take(3000)

                    if (store.upsertMessage(folder, uidValidity, uid, subject, senderName, senderEmail, dateRaw, cleanBody, isRead)) {
                        imported++
                    }
                }
                sendCmd("A999", "LOGOUT", out, inp)
            }

            val stamp = SimpleDateFormat("h:mm a", Locale.US).format(Date())
            store.setLastSyncAt(stamp)
            imported
        }
    }
}
