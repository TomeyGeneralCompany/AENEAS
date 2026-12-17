package com.tomeygeneral.aeneas

import android.annotation.SuppressLint
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import androidx.webkit.WebViewAssetLoader
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private lateinit var store: AeneasStore
    private lateinit var licenseGuard: LicenseGuard
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        store = AeneasStore(applicationContext)
        licenseGuard = LicenseGuard(applicationContext)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = false
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(
                    view: WebView,
                    request: WebResourceRequest
                ): WebResourceResponse? = assetLoader.shouldInterceptRequest(request.url)

                override fun shouldOverrideUrlLoading(
                    view: WebView,
                    request: WebResourceRequest
                ): Boolean {
                    val uri = request.url
                    if (uri.scheme == "https" && uri.host != "appassets.androidplatform.net") {
                        startActivity(Intent(Intent.ACTION_VIEW, uri))
                        return true
                    }
                    return false
                }
            }
            addJavascriptInterface(AeneasJsBridge(), "AeneasAndroid")
        }

        setContentView(webView)
        webView.loadUrl("https://appassets.androidplatform.net/assets/index.html")
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }

    private fun resolveCallback(cbId: String, payload: JSONObject) {
        val js = "window.__aeneasResolve(${JSONObject.quote(cbId)}, ${JSONObject.quote(payload.toString())});"
        runOnUiThread { webView.evaluateJavascript(js, null) }
    }

    inner class AeneasJsBridge {
        @JavascriptInterface
        fun openExternalUrl(url: String) {
            val uri = Uri.parse(url.trim())
            if (uri.scheme == "https") {
                runOnUiThread {
                    runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri)) }
                }
            }
        }

        @JavascriptInterface
        fun invoke(cbId: String, action: String, payloadJson: String) {
            scope.launch {
                val out = try {
                    val body = if (payloadJson.isBlank()) JSONObject() else JSONObject(payloadJson)
                    val license = licenseGuard.verifyCurrentStatus()
                    val isUnlocked = license.optBoolean("ok", false)
                    val gatedActions = setOf("saveAndConnect", "syncNow", "addRule", "updateRule", "deleteRule")

                    if (!isUnlocked && action in gatedActions) {
                        JSONObject().apply {
                            put("ok", false)
                            put("license_locked", true)
                            put("error", license.optString("reason", "Activate your AENEAS license first."))
                            put("license", license)
                        }
                    } else {
                        val rules = RuleEngine.load(store.rulesFile)
                        when (action) {
                            "getState" -> {
                                val q = body.optString("q", "")
                                val unread = body.optBoolean("unread", false)
                                JSONObject().apply {
                                    put("ok", true)
                                    put("license", license)
                                    put("presets", Presets.toJsonArray())
                                    put("settings", store.getSettingsJson())
                                    put("rules", JSONArray().apply { rules.forEach { put(it.toJson()) } })
                                    put("dashboard", store.buildDashboardJson(rules, q, unread))
                                }
                            }
                            "activateLicense" -> {
                                val key = body.optString("license_key", "")
                                val res = licenseGuard.activateKey(key)
                                JSONObject().apply {
                                    put("ok", res.optBoolean("ok", false))
                                    put("error", res.optString("reason", ""))
                                    put("license", res)
                                }
                            }
                            "saveAndConnect" -> {
                                val provider = body.optString("provider", "gmail")
                                val host = body.optString("imap_host", "")
                                val port = body.optInt("imap_port", 993)
                                val folder = body.optString("imap_folder", "INBOX")
                                val username = body.optString("imap_username", "")
                                val pass = body.optString("app_password", "")
                                store.saveSettings(provider, host, port, folder, username, pass)
                                val effectivePass = store.getAppPassword()
                                val test = ImapSyncClient.testLogin(host, port, folder, username, effectivePass)
                                if (test.isFailure) {
                                    JSONObject().put("ok", false).put("error", test.exceptionOrNull()?.message ?: "Sign-in failed.")
                                } else {
                                    val sync = ImapSyncClient.syncOnce(store)
                                    JSONObject().put("ok", true).put("imported", sync.getOrDefault(0))
                                }
                            }
                            "syncNow" -> {
                                val sync = ImapSyncClient.syncOnce(store)
                                if (sync.isFailure) {
                                    JSONObject().put("ok", false).put("error", sync.exceptionOrNull()?.message ?: "Sync failed.")
                                } else {
                                    JSONObject().put("ok", true).put("imported", sync.getOrDefault(0))
                                }
                            }
                            "addRule" -> {
                                val rule = BucketRule.fromJson(body, forcedId = "")
                                RuleEngine.save(store.rulesFile, rules + rule)
                                JSONObject().put("ok", true).put("rule", rule.toJson())
                            }
                            "updateRule" -> {
                                val rid = body.optString("id")
                                val updated = BucketRule.fromJson(body, forcedId = rid)
                                RuleEngine.save(store.rulesFile, rules.map { if (it.id == rid) updated else it })
                                JSONObject().put("ok", true).put("rule", updated.toJson())
                            }
                            "deleteRule" -> {
                                val rid = body.optString("id")
                                RuleEngine.save(store.rulesFile, rules.filterNot { it.id == rid })
                                JSONObject().put("ok", true)
                            }
                            "getMessage" -> {
                                val id = body.optLong("id")
                                val m = store.getMessage(id)
                                if (m == null) JSONObject().put("ok", false).put("error", "Not found.")
                                else JSONObject().put("ok", true).put("message", m.toFullJson())
                            }
                            "setRead" -> {
                                store.setMessageRead(body.optLong("id"), body.optBoolean("is_read", true))
                                JSONObject().put("ok", true)
                            }
                            else -> JSONObject().put("ok", false).put("error", "Unknown action.")
                        }
                    }
                } catch (e: Exception) {
                    JSONObject().put("ok", false).put("error", e.message ?: "Unexpected error.")
                }
                resolveCallback(cbId, out)
            }
        }
    }
}
