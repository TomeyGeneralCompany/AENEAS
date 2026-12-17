package com.tomeygeneral.aeneas

import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.security.SecureRandom

data class BucketRule(
    val id: String,
    val name: String,
    val keywords: List<String>,
    val matchMode: String = "any",
    val senderFilter: String = "",
    val excludeKeywords: List<String> = emptyList(),
    val searchIn: String = "both",
    val color: String = "teal",
    val enabled: Boolean = true,
) {
    fun toJson(): JSONObject = JSONObject().apply {
        put("id", id)
        put("name", name)
        put("keywords", JSONArray(keywords))
        put("match_mode", matchMode)
        put("sender_filter", senderFilter)
        put("exclude_keywords", JSONArray(excludeKeywords))
        put("search_in", searchIn)
        put("color", color)
        put("enabled", enabled)
    }

    companion object {
        private val rng = SecureRandom()

        fun cleanTerms(raw: Any?): List<String> {
            val parts: List<String> = when (raw) {
                is JSONArray -> (0 until raw.length()).map { raw.optString(it, "") }
                is List<*> -> raw.map { it?.toString() ?: "" }
                is String -> raw.split(Regex("[,\\n;]+"))
                else -> emptyList()
            }
            val seen = LinkedHashSet<String>()
            val out = ArrayList<String>()
            for (p in parts) {
                val cleaned = p.trim().replace(Regex("\\s+"), " ").take(120)
                if (cleaned.isNotEmpty() && seen.add(cleaned.lowercase())) {
                    out.add(cleaned)
                }
            }
            return out
        }

        private fun slugify(name: String): String {
            val base = name.trim().lowercase().replace(Regex("[^a-z0-9]+"), "-").trim('-').take(40)
            val hex = (0 until 3).joinToString("") { "%02x".format(rng.nextInt(256)) }
            return "${base.ifEmpty { "bucket" }}-$hex"
        }

        fun fromJson(obj: JSONObject, forcedId: String? = null): BucketRule {
            val name = obj.optString("name", "").trim().replace(Regex("\\s+"), " ").take(80)
            require(name.isNotEmpty()) { "Give your bucket a name first." }
            val keywords = cleanTerms(obj.opt("keywords"))
            val sender = cleanTerms(obj.optString("sender_filter", "")).joinToString(", ").take(240)
            require(keywords.isNotEmpty() || sender.isNotEmpty()) {
                "Type at least one word to look for or pick a sender."
            }
            val mode = if (obj.optString("match_mode", "any").lowercase() == "all") "all" else "any"
            val searchIn = when (obj.optString("search_in", "both").lowercase()) {
                "subject" -> "subject"
                "body" -> "body"
                else -> "both"
            }
            val color = when (obj.optString("color", "teal").lowercase()) {
                "crimson", "amber", "slate" -> obj.optString("color").lowercase()
                else -> "teal"
            }
            val rawId = (forcedId ?: obj.optString("id", "")).replace(Regex("[^a-zA-Z0-9_-]+"), "").take(60)
            return BucketRule(
                id = rawId.ifEmpty { slugify(name) },
                name = name,
                keywords = keywords,
                matchMode = mode,
                senderFilter = sender,
                excludeKeywords = cleanTerms(obj.opt("exclude_keywords")),
                searchIn = searchIn,
                color = color,
                enabled = obj.optBoolean("enabled", true),
            )
        }
    }
}

object RuleEngine {
    val DEFAULTS: List<BucketRule> = listOf(
        BucketRule("urgent-quotes", "Urgent & Quotes", listOf("quote", "estimate", "urgent", "asap", "proposal"), "any", "", listOf("unsubscribe"), "both", "crimson", true),
        BucketRule("bills-receipts", "Bills & Receipts", listOf("invoice", "receipt", "bill", "payment", "statement"), "any", "", emptyList(), "both", "teal", true),
        BucketRule("packages-orders", "Packages & Orders", listOf("shipped", "tracking", "delivery", "shipment", "order"), "any", "", emptyList(), "both", "amber", true),
        BucketRule("family-friends", "Family & Friends", listOf("dinner", "weekend", "birthday", "photos", "visit"), "any", "", emptyList(), "both", "slate", true),
    )

    fun load(file: File): List<BucketRule> {
        if (!file.isFile) {
            save(file, DEFAULTS)
            return DEFAULTS
        }
        return try {
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val arr = root.optJSONArray("rules") ?: return DEFAULTS
            val list = ArrayList<BucketRule>()
            for (i in 0 until arr.length()) {
                arr.optJSONObject(i)?.let {
                    runCatching { list.add(BucketRule.fromJson(it)) }
                }
            }
            list
        } catch (_: Exception) {
            DEFAULTS
        }
    }

    fun save(file: File, rules: List<BucketRule>): List<BucketRule> {
        file.parentFile?.mkdirs()
        val payload = JSONObject().apply {
            put("schema_version", 1)
            put("rules", JSONArray().apply { rules.forEach { put(it.toJson()) } })
        }
        val tmp = File(file.parentFile, "${file.name}.tmp")
        tmp.writeText(payload.toString(2) + "\n", Charsets.UTF_8)
        if (!tmp.renameTo(file)) {
            file.writeText(payload.toString(2) + "\n", Charsets.UTF_8)
            tmp.delete()
        }
        return rules
    }

    private fun senderMatches(senderEmail: String, senderName: String, filter: String): Boolean {
        val tokens = BucketRule.cleanTerms(filter)
        if (tokens.isEmpty()) return true
        val emailLow = senderEmail.trim().lowercase()
        val combined = "${senderName.trim().lowercase()} <$emailLow>"
        return tokens.any { tok ->
            val t = tok.lowercase()
            if (t.startsWith("@")) emailLow.endsWith(t) || emailLow.contains(t)
            else emailLow.contains(t) || combined.contains(t)
        }
    }

    fun matchRule(subject: String, senderEmail: String, senderName: String, body: String, rule: BucketRule): List<String>? {
        if (!rule.enabled) return null
        if (rule.senderFilter.isNotEmpty() && !senderMatches(senderEmail, senderName, rule.senderFilter)) return null
        val haystack = when (rule.searchIn) {
            "subject" -> subject.lowercase()
            "body" -> body.lowercase()
            else -> "$subject\n$body".lowercase()
        }
        for (excl in rule.excludeKeywords) {
            if (excl.isNotEmpty() && haystack.contains(excl.lowercase())) return null
        }
        val hits = ArrayList<String>()
        if (rule.keywords.isNotEmpty()) {
            for (kw in rule.keywords) {
                if (haystack.contains(kw.lowercase())) hits.add(kw)
            }
            if (rule.matchMode == "all") {
                if (hits.size != rule.keywords.size) return null
            } else if (hits.isEmpty()) {
                return null
            }
        }
        if (rule.senderFilter.isNotEmpty() && hits.isEmpty()) {
            hits.add("from:${rule.senderFilter}")
        }
        return hits
    }
}
