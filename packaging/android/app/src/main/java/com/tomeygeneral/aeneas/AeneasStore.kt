package com.tomeygeneral.aeneas

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

data class StoredMessage(
    val id: Long,
    val uid: String,
    val subject: String,
    val senderName: String,
    val senderEmail: String,
    val receivedAt: String,
    val snippet: String,
    val bodyText: String,
    val isRead: Boolean,
) {
    fun toSummaryJson(): JSONObject = JSONObject().apply {
        put("id", id)
        put("uid", uid)
        put("subject", subject)
        put("sender_name", senderName)
        put("sender_email", senderEmail)
        put("received_at", receivedAt)
        put("snippet", snippet)
        put("is_read", isRead)
    }

    fun toFullJson(): JSONObject = toSummaryJson().apply {
        put("body_text", bodyText)
    }
}

class AeneasStore(context: Context) : SQLiteOpenHelper(context, "aeneas.db", null, 1) {
    val rulesFile = File(context.filesDir, "rules.json")

    private val prefs = context.getSharedPreferences("aeneas_settings", Context.MODE_PRIVATE)
    private val securePrefs = EncryptedSharedPreferences.create(
        context,
        "aeneas_secret_prefs",
        MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build(),
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
    )

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                folder TEXT NOT NULL,
                uidvalidity TEXT NOT NULL,
                uid TEXT NOT NULL,
                subject TEXT NOT NULL,
                sender_name TEXT NOT NULL,
                sender_email TEXT NOT NULL,
                received_at TEXT NOT NULL,
                snippet TEXT NOT NULL,
                body_text TEXT NOT NULL,
                is_read INTEGER NOT NULL DEFAULT 0,
                UNIQUE(folder, uidvalidity, uid)
            )
        """.trimIndent())
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) = Unit

    fun saveSettings(
        provider: String,
        host: String,
        port: Int,
        folder: String,
        username: String,
        appPassword: String?,
    ) {
        prefs.edit()
            .putString("provider", provider.ifBlank { "gmail" })
            .putString("imap_host", host.trim())
            .putInt("imap_port", if (port in 1..65535) port else 993)
            .putString("imap_folder", folder.trim().ifBlank { "INBOX" })
            .putString("imap_username", username.trim())
            .apply()
        if (!appPassword.isNullOrBlank()) {
            securePrefs.edit()
                .putString("app_password", appPassword.replace(" ", "").trim())
                .apply()
        }
    }

    fun getAppPassword(): String = securePrefs.getString("app_password", "") ?: ""

    fun getSettingsJson(): JSONObject = JSONObject().apply {
        put("provider", prefs.getString("provider", "gmail") ?: "gmail")
        put("imap_host", prefs.getString("imap_host", "imap.gmail.com") ?: "imap.gmail.com")
        put("imap_port", prefs.getInt("imap_port", 993))
        put("imap_folder", prefs.getString("imap_folder", "INBOX") ?: "INBOX")
        put("imap_username", prefs.getString("imap_username", "") ?: "")
        put("has_password", getAppPassword().isNotEmpty())
        put("last_sync_at", prefs.getString("last_sync_at", "") ?: "")
    }

    fun setLastSyncAt(stamp: String) {
        prefs.edit().putString("last_sync_at", stamp).apply()
    }

    fun upsertMessage(
        folder: String,
        uidValidity: String,
        uid: String,
        subject: String,
        senderName: String,
        senderEmail: String,
        receivedAt: String,
        bodyText: String,
        isRead: Boolean,
    ): Boolean {
        val snippet = bodyText.replace(Regex("\\s+"), " ").trim().take(200)
        val cv = ContentValues().apply {
            put("folder", folder)
            put("uidvalidity", uidValidity)
            put("uid", uid)
            put("subject", subject)
            put("sender_name", senderName)
            put("sender_email", senderEmail)
            put("received_at", receivedAt)
            put("snippet", snippet)
            put("body_text", bodyText)
            put("is_read", if (isRead) 1 else 0)
        }
        val rowId = writableDatabase.insertWithOnConflict(
            "messages", null, cv, SQLiteDatabase.CONFLICT_IGNORE
        )
        return rowId != -1L
    }

    fun listMessages(search: String = "", unreadOnly: Boolean = false): List<StoredMessage> {
        val out = ArrayList<StoredMessage>()
        val q = search.trim().lowercase()
        readableDatabase.rawQuery(
            "SELECT id, uid, subject, sender_name, sender_email, received_at, snippet, body_text, is_read FROM messages ORDER BY id DESC LIMIT 300",
            null
        ).use { c ->
            while (c.moveToNext()) {
                val msg = StoredMessage(
                    id = c.getLong(0),
                    uid = c.getString(1),
                    subject = c.getString(2),
                    senderName = c.getString(3),
                    senderEmail = c.getString(4),
                    receivedAt = c.getString(5),
                    snippet = c.getString(6),
                    bodyText = c.getString(7),
                    isRead = c.getInt(8) != 0,
                )
                if (unreadOnly && msg.isRead) continue
                if (q.isNotEmpty()) {
                    val hay = "${msg.subject} ${msg.senderName} ${msg.senderEmail} ${msg.bodyText}".lowercase()
                    if (!hay.contains(q)) continue
                }
                out.add(msg)
            }
        }
        return out
    }

    fun getMessage(id: Long): StoredMessage? {
        readableDatabase.rawQuery(
            "SELECT id, uid, subject, sender_name, sender_email, received_at, snippet, body_text, is_read FROM messages WHERE id = ?",
            arrayOf(id.toString())
        ).use { c ->
            if (!c.moveToFirst()) return null
            return StoredMessage(
                c.getLong(0), c.getString(1), c.getString(2), c.getString(3),
                c.getString(4), c.getString(5), c.getString(6), c.getString(7), c.getInt(8) != 0
            )
        }
    }

    fun setMessageRead(id: Long, isRead: Boolean) {
        val cv = ContentValues().apply { put("is_read", if (isRead) 1 else 0) }
        writableDatabase.update("messages", cv, "id = ?", arrayOf(id.toString()))
    }

    fun buildDashboardJson(rules: List<BucketRule>, search: String, unreadOnly: Boolean): JSONObject {
        val allMsgs = listMessages(search, unreadOnly)
        val bucketLists = LinkedHashMap<String, MutableList<StoredMessage>>()
        rules.forEach { bucketLists[it.id] = ArrayList() }
        val unmatched = ArrayList<StoredMessage>()

        for (m in allMsgs) {
            var matchedAny = false
            for (r in rules) {
                if (RuleEngine.matchRule(m.subject, m.senderEmail, m.senderName, m.bodyText, r) != null) {
                    bucketLists[r.id]?.add(m)
                    matchedAny = true
                }
            }
            if (!matchedAny) unmatched.add(m)
        }

        val bucketsJson = JSONArray()
        for (r in rules) {
            val msgs = bucketLists[r.id] ?: emptyList()
            bucketsJson.put(JSONObject().apply {
                put("rule", r.toJson())
                put("total_count", msgs.size)
                put("unread_count", msgs.count { !it.isRead })
                put("messages", JSONArray().apply { msgs.forEach { put(it.toSummaryJson()) } })
            })
        }

        return JSONObject().apply {
            put("total_messages", allMsgs.size)
            put("total_unread", allMsgs.count { !it.isRead })
            put("buckets", bucketsJson)
            put("unmatched", JSONArray().apply { unmatched.forEach { put(it.toSummaryJson()) } })
        }
    }
}
