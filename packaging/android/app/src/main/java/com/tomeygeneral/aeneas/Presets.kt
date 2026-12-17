package com.tomeygeneral.aeneas

import org.json.JSONArray
import org.json.JSONObject

data class ProviderPreset(
    val id: String,
    val label: String,
    val imapHost: String,
    val imapPort: Int,
    val defaultFolder: String,
    val appPasswordUrl: String,
    val appPasswordLabel: String,
    val usernameHint: String,
    val steps: List<String>,
    val notes: String,
) {
    fun toJson(): JSONObject = JSONObject().apply {
        put("id", id)
        put("label", label)
        put("imap_host", imapHost)
        put("imap_port", imapPort)
        put("default_folder", defaultFolder)
        put("uses_ssl", true)
        put("app_password_url", appPasswordUrl)
        put("app_password_label", appPasswordLabel)
        put("username_hint", usernameHint)
        put("steps", JSONArray(steps))
        put("notes", notes)
    }
}

object Presets {
    val ALL: List<ProviderPreset> = listOf(
        ProviderPreset(
            id = "gmail",
            label = "Gmail",
            imapHost = "imap.gmail.com",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "https://myaccount.google.com/apppasswords",
            appPasswordLabel = "Open Google App Passwords",
            usernameHint = "you@gmail.com",
            steps = listOf(
                "Tap the big red button below to open your Google App Passwords page (sign in if it asks).",
                "Type 'AENEAS' in the box and tap Create. Google will show a 16-letter code.",
                "Copy that 16-letter code and paste it on the next screen. Spaces do not matter!"
            ),
            notes = "If Google says App Passwords isn't available yet, turn on '2-Step Verification' in Google Security first."
        ),
        ProviderPreset(
            id = "yahoo",
            label = "Yahoo Mail",
            imapHost = "imap.mail.yahoo.com",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "https://login.yahoo.com/myaccount/security/app-password",
            appPasswordLabel = "Open Yahoo App Passwords",
            usernameHint = "you@yahoo.com",
            steps = listOf(
                "Tap the big red button below to open your Yahoo Security page and sign in.",
                "Tap 'Generate app password', type 'AENEAS', and tap Generate.",
                "Copy the 16-letter code Yahoo gives you and paste it on the next screen."
            ),
            notes = "Works with @yahoo.com, @ymail.com, and @rocketmail.com email addresses."
        ),
        ProviderPreset(
            id = "outlook",
            label = "Outlook / Hotmail / Live",
            imapHost = "outlook.office365.com",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "https://account.live.com/proofs/manage/additional",
            appPasswordLabel = "Open Microsoft App Passwords",
            usernameHint = "you@outlook.com",
            steps = listOf(
                "Tap the big red button below to open Microsoft Security and sign in.",
                "Turn on Two-step verification, then under 'App passwords' tap 'Create a new app password'.",
                "Copy the new code Microsoft shows you and paste it on the next screen."
            ),
            notes = "Works for @outlook.com, @hotmail.com, @live.com, and Microsoft 365."
        ),
        ProviderPreset(
            id = "gmx",
            label = "GMX Mail",
            imapHost = "imap.gmx.com",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "https://support.gmx.com/pop-imap/imap/index.html",
            appPasswordLabel = "Open GMX Setup Guide",
            usernameHint = "you@gmx.com",
            steps = listOf(
                "Sign in to GMX in your browser, open Settings -> POP3 & IMAP, allow email apps, and save.",
                "If you use 2-step login on GMX, create an application-specific password called 'AENEAS'.",
                "Enter your full GMX email and password on the next screen."
            ),
            notes = "For gmx.de / gmx.at / gmx.ch accounts, open Advanced Server Settings and use imap.gmx.net."
        ),
        ProviderPreset(
            id = "icloud",
            label = "iCloud Mail (Apple)",
            imapHost = "imap.mail.me.com",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "https://account.apple.com/account/manage",
            appPasswordLabel = "Open Apple Account Passwords",
            usernameHint = "you@icloud.com",
            steps = listOf(
                "Tap the big red button below to sign in to your Apple Account.",
                "Tap 'Sign-In and Security', then 'App-Specific Passwords', then '+' and name it 'AENEAS'.",
                "Copy the 16-letter code Apple gives you and paste it on the next screen."
            ),
            notes = "Works with @icloud.com, @me.com, and @mac.com email addresses."
        ),
        ProviderPreset(
            id = "custom",
            label = "Other Email Provider",
            imapHost = "",
            imapPort = 993,
            defaultFolder = "INBOX",
            appPasswordUrl = "",
            appPasswordLabel = "",
            usernameHint = "you@yourdomain.com",
            steps = listOf(
                "Check your email provider's help page for their 'IMAP server' address.",
                "Open 'Advanced server settings' on the next screen and enter it (port is usually 993).",
                "Enter your full email address and password, then tap Connect."
            ),
            notes = "Works with any standard IMAP4-SSL email server."
        )
    )

    fun toJsonArray(): JSONArray = JSONArray().apply {
        ALL.forEach { put(it.toJson()) }
    }
}
