package com.tomeygeneral.aeneas

import android.annotation.SuppressLint
import android.content.Context
import android.provider.Settings
import android.util.Base64
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.security.MessageDigest
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/**
 * Native Android Gumroad v2 License Guard for AENEAS.
 *
 * Mirrors the desktop WALT / MAVIS / AENEAS license architecture:
 * - Zero-server 2-phase Gumroad verification (probe increment_uses_count=false -> refund/dispute/max-uses -> commit increment_uses_count=true)
 * - Hardware-bound offline perpetual receipt (AEN-GUM1.<payload>.<hmac>) tied to Android device fingerprint (AEN-HW-...)
 * - Stored encrypted at rest inside Android Keystore EncryptedSharedPreferences
 */
class LicenseGuard(private val context: Context) {

    companion object {
        const val GUMROAD_VERIFY_URL = "https://api.gumroad.com/v2/licenses/verify"
        const val GUMROAD_MAX_USES = 2
        const val PURCHASE_URL = "https://tomeygeneral.gumroad.com"
        const val LICENSE_PRICE = "$40 one-time (no subscription)"
        const val SUPPORT_EMAIL = "tomeygeneral@gmail.com"

        // Paste your Gumroad Product ID(s) here before publishing to Google Play / APK release.
        val GUMROAD_PRODUCT_IDS: Map<String, String> = mapOf(
            "aeneas_standalone" to "-UQskYLewFDnE5Sm17GsyA==",
            "complete_suite" to "fp-4_o-iAw3HhV2jhskIKw==",
        )

        private const val RECEIPT_PREFIX = "AEN-GUM1."
        private const val PREF_RECEIPT = "aeneas_license_receipt"
        private const val SEAL_PEPPER = "TomeyGeneral::AENEAS::2Thess3:3::GumroadHardwareSeal::v1"
    }

    private val securePrefs = EncryptedSharedPreferences.create(
        context,
        "aeneas_license_prefs",
        MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build(),
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
    )

    @SuppressLint("HardwareIds")
    fun getMachineId(): String {
        val androidId = runCatching {
            Settings.Secure.getString(context.contentResolver, Settings.Secure.ANDROID_ID)
        }.getOrNull().orEmpty()
        val raw = "aeneas-android|${context.packageName}|$androidId"
        val digest = MessageDigest.getInstance("SHA-256").digest(raw.toByteArray(Charsets.UTF_8))
        val hex = digest.joinToString("") { "%02X".format(it) }.take(16)
        return "AEN-HW-${hex.substring(0, 4)}-${hex.substring(4, 8)}-${hex.substring(8, 12)}-${hex.substring(12, 16)}"
    }

    private fun configuredProducts(): List<Pair<String, String>> =
        GUMROAD_PRODUCT_IDS.entries
            .map { it.key to it.value.trim() }
            .filter { it.second.isNotEmpty() }

    private fun computeHmac(payloadB64: String, machineId: String): String {
        val secret = MessageDigest.getInstance("SHA-256")
            .digest("$SEAL_PEPPER|$machineId".toByteArray(Charsets.UTF_8))
        val mac = Mac.getInstance("HmacSHA256")
        mac.init(SecretKeySpec(secret, "HmacSHA256"))
        val sig = mac.doFinal(payloadB64.toByteArray(Charsets.UTF_8))
        return Base64.encodeToString(sig, Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP)
    }

    private fun constantTimeEquals(a: String, b: String): Boolean {
        val ab = a.toByteArray(Charsets.UTF_8)
        val bb = b.toByteArray(Charsets.UTF_8)
        return MessageDigest.isEqual(ab, bb)
    }

    private fun mintReceipt(productId: String, tier: String, licenseKey: String, email: String, uses: Int): String {
        val mid = getMachineId()
        val nowIso = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US).apply {
            timeZone = TimeZone.getTimeZone("UTC")
        }.format(Date())
        val payload = JSONObject().apply {
            put("v", 1)
            put("app", "AENEAS")
            put("tier", tier)
            put("product_id", productId)
            put("machine_id", mid)
            put("licensee", email.ifBlank { "Gumroad Customer" })
            put("key_tail", licenseKey.takeLast(8))
            put("uses", uses)
            put("activated_at", nowIso)
        }.toString()
        val payloadB64 = Base64.encodeToString(
            payload.toByteArray(Charsets.UTF_8),
            Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP,
        )
        val sig = computeHmac(payloadB64, mid)
        return "$RECEIPT_PREFIX$payloadB64.$sig"
    }

    private fun verifyReceipt(receipt: String): JSONObject {
        val mid = getMachineId()
        if (!receipt.startsWith(RECEIPT_PREFIX)) {
            return statusJson(false, "ERR-LICENSE-FORMAT", "Stored license token format is invalid.", mid)
        }
        val parts = receipt.removePrefix(RECEIPT_PREFIX).split(".")
        if (parts.size != 2) {
            return statusJson(false, "ERR-LICENSE-FORMAT", "Stored license token is malformed.", mid)
        }
        val payloadB64 = parts[0]
        val providedSig = parts[1]
        val expectedSig = computeHmac(payloadB64, mid)
        if (!constantTimeEquals(providedSig, expectedSig)) {
            return statusJson(false, "ERR-HW-MISMATCH", "License receipt does not match this device.", mid)
        }
        val payloadJson = runCatching {
            val raw = Base64.decode(payloadB64, Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP)
            JSONObject(String(raw, Charsets.UTF_8))
        }.getOrNull() ?: return statusJson(false, "ERR-LICENSE-FORMAT", "Corrupted license payload.", mid)

        if (payloadJson.optString("machine_id") != mid) {
            return statusJson(false, "ERR-HW-MISMATCH", "License is locked to a different device.", mid)
        }
        return statusJson(
            ok = true,
            errorCode = "",
            reason = "Activated on this device.",
            machineId = mid,
            licensee = payloadJson.optString("licensee", "Gumroad Customer"),
            productId = payloadJson.optString("product_id", ""),
            tier = payloadJson.optString("tier", "aeneas_standalone"),
            activatedAt = payloadJson.optString("activated_at", ""),
        )
    }

    fun verifyCurrentStatus(): JSONObject {
        val saved = securePrefs.getString(PREF_RECEIPT, "").orEmpty().trim()
        if (saved.isEmpty()) {
            return statusJson(
                ok = false,
                errorCode = "ERR-NO-LICENSE",
                reason = "Enter your Gumroad license key to unlock AENEAS.",
                machineId = getMachineId(),
            )
        }
        return verifyReceipt(saved)
    }

    fun activateKey(rawKey: String): JSONObject {
        val key = rawKey.trim()
        val mid = getMachineId()
        if (key.length < 8) {
            return statusJson(false, "ERR-INVALID-KEY", "Please enter a valid Gumroad license key.", mid)
        }
        val products = configuredProducts()
        if (products.isEmpty()) {
            return statusJson(
                false,
                "ERR-PRODUCT-UNCONFIGURED",
                "Gumroad Product ID is not configured in this build yet.",
                mid,
            )
        }

        var lastErrorCode = "ERR-GUMROAD-INVALID"
        var lastReason = "License key was not recognized for AENEAS."

        for ((tier, productId) in products) {
            val probe = postGumroad(productId, key, incrementUses = false)
            if (!probe.optBoolean("success", false)) {
                val msg = probe.optString("message", "")
                if (probe.optBoolean("_network_error", false)) {
                    return statusJson(false, "ERR-GUMROAD-NETWORK", msg.ifBlank { "Could not reach Gumroad. Check your internet connection." }, mid)
                }
                if (msg.isNotBlank()) lastReason = msg
                continue
            }

            val purchase = probe.optJSONObject("purchase") ?: JSONObject()
            if (purchase.optBoolean("refunded", false) ||
                purchase.optBoolean("chargebacked", false) ||
                purchase.optBoolean("disputed", false)
            ) {
                return statusJson(false, "ERR-GUMROAD-REVOKED", "This license has been refunded or disputed.", mid)
            }

            val currentUses = probe.optInt("uses", 0)
            if (currentUses >= GUMROAD_MAX_USES) {
                return statusJson(
                    false,
                    "ERR-GUMROAD-USES-EXCEEDED",
                    "This license key has reached its maximum of $GUMROAD_MAX_USES device activations.",
                    mid,
                )
            }

            // Phase 2: commit activation slot
            val commit = postGumroad(productId, key, incrementUses = true)
            if (!commit.optBoolean("success", false)) {
                lastErrorCode = "ERR-GUMROAD-COMMIT"
                lastReason = commit.optString("message", "Could not finalize activation with Gumroad.")
                continue
            }

            val commitPurchase = commit.optJSONObject("purchase") ?: purchase
            val email = commitPurchase.optString("email", "").ifBlank { "Gumroad Customer" }
            val uses = commit.optInt("uses", currentUses + 1)
            val receipt = mintReceipt(productId, tier, key, email, uses)
            securePrefs.edit().putString(PREF_RECEIPT, receipt).apply()
            return verifyReceipt(receipt)
        }

        return statusJson(false, lastErrorCode, lastReason, mid)
    }

    private fun postGumroad(productId: String, licenseKey: String, incrementUses: Boolean): JSONObject {
        return try {
            val conn = (URL(GUMROAD_VERIFY_URL).openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 15000
                readTimeout = 15000
                doOutput = true
                setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
                setRequestProperty("Accept", "application/json")
            }
            val form = "product_id=${URLEncoder.encode(productId, "UTF-8")}" +
                "&license_key=${URLEncoder.encode(licenseKey, "UTF-8")}" +
                "&increment_uses_count=${if (incrementUses) "true" else "false"}"
            OutputStreamWriter(conn.outputStream, Charsets.UTF_8).use { it.write(form) }
            val stream = if (conn.responseCode in 200..299) conn.inputStream else (conn.errorStream ?: conn.inputStream)
            val body = BufferedReader(InputStreamReader(stream, Charsets.UTF_8)).use { it.readText() }
            conn.disconnect()
            JSONObject(body)
        } catch (e: Exception) {
            JSONObject().apply {
                put("success", false)
                put("_network_error", true)
                put("message", "Could not reach Gumroad verification server: ${e.message ?: "network error"}")
            }
        }
    }

    private fun statusJson(
        ok: Boolean,
        errorCode: String,
        reason: String,
        machineId: String,
        licensee: String = "",
        productId: String = "",
        tier: String = "",
        activatedAt: String = "",
    ): JSONObject = JSONObject().apply {
        put("ok", ok)
        put("error_code", errorCode)
        put("reason", reason)
        put("machine_id", machineId)
        put("licensee", licensee)
        put("product_id", productId)
        put("tier", tier)
        put("activated_at", activatedAt)
        put("purchase_url", PURCHASE_URL)
        put("license_price", LICENSE_PRICE)
        put("support_email", SUPPORT_EMAIL)
        put("gumroad_configured", configuredProducts().isNotEmpty())
        put("configured_products", JSONArray().apply { configuredProducts().forEach { put(it.first) } })
    }
}
