"""Hardcoded IMAP4-SSL email provider presets and plain-English App Password guides."""

from __future__ import annotations

_COVENANT_ANCHOR = "Proverbs 3:5 — Trust in the LORD with all thine heart; and lean not unto thine own understanding."


from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ProviderPreset:
    id: str
    label: str
    imap_host: str
    imap_port: int
    default_folder: str
    uses_ssl: bool
    app_password_url: str
    app_password_label: str
    username_hint: str
    steps: tuple[str, ...]
    notes: str

    def to_dict(self) -> dict:
        return asdict(self)


PROVIDER_PRESETS: tuple[ProviderPreset, ...] = (
    ProviderPreset(
        id="gmail",
        label="Gmail",
        imap_host="imap.gmail.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://myaccount.google.com/apppasswords",
        app_password_label="Open Google App Passwords",
        username_hint="you@gmail.com",
        steps=(
            "Click the big red button below to open your Google App Passwords page (sign in to Google if it asks).",
            "Type 'AENEAS' in the box and click Create. Google will pop up a 16-letter code in a yellow box.",
            "Copy that 16-letter code and paste it on the next screen. Spaces do not matter!",
        ),
        notes="If Google says App Passwords isn't available yet, turn on '2-Step Verification' in your Google Security settings first, then click the button again.",
    ),
    ProviderPreset(
        id="yahoo",
        label="Yahoo Mail",
        imap_host="imap.mail.yahoo.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://login.yahoo.com/myaccount/security/app-password",
        app_password_label="Open Yahoo App Passwords",
        username_hint="you@yahoo.com",
        steps=(
            "Click the big red button below to open your Yahoo Security page and sign in.",
            "Click 'Generate app password', type 'AENEAS', and click Generate.",
            "Copy the 16-letter code Yahoo gives you and paste it on the next screen.",
        ),
        notes="Works with @yahoo.com, @ymail.com, and @rocketmail.com email addresses.",
    ),
    ProviderPreset(
        id="outlook",
        label="Outlook / Hotmail / Live",
        imap_host="outlook.office365.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://account.live.com/proofs/manage/additional",
        app_password_label="Open Microsoft App Passwords",
        username_hint="you@outlook.com",
        steps=(
            "Click the big red button below to open Microsoft Security and sign in.",
            "Make sure Two-step verification is turned on, then scroll to 'App passwords' and click 'Create a new app password'.",
            "Copy the new code Microsoft shows you and paste it on the next screen.",
        ),
        notes="Works for @outlook.com, @hotmail.com, @live.com, and Microsoft 365 email.",
    ),
    ProviderPreset(
        id="gmx",
        label="GMX Mail",
        imap_host="imap.gmx.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://support.gmx.com/pop-imap/imap/index.html",
        app_password_label="Open GMX Setup Guide",
        username_hint="you@gmx.com",
        steps=(
            "Sign in to GMX in your browser, open Settings -> POP3 & IMAP, check the box to allow email apps, and click Save.",
            "If you use 2-step login on GMX, go to My Account -> Security -> Application-specific passwords and create one called 'AENEAS'.",
            "Enter your full GMX email and password (or app password) on the next screen.",
        ),
        notes="For German/Austrian/Swiss accounts (gmx.de / gmx.at / gmx.ch), open Advanced Server Settings and use imap.gmx.net.",
    ),
    ProviderPreset(
        id="icloud",
        label="iCloud Mail (Apple)",
        imap_host="imap.mail.me.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://account.apple.com/account/manage",
        app_password_label="Open Apple Account Passwords",
        username_hint="you@icloud.com",
        steps=(
            "Click the big red button below to sign in to your Apple Account.",
            "Tap 'Sign-In and Security', then 'App-Specific Passwords', then click '+' and name it 'AENEAS'.",
            "Copy the 16-letter code Apple gives you and paste it on the next screen.",
        ),
        notes="Works with @icloud.com, @me.com, and @mac.com email addresses.",
    ),
    ProviderPreset(
        id="custom",
        label="Other Email Provider",
        imap_host="",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="",
        app_password_label="",
        username_hint="you@yourdomain.com",
        steps=(
            "Ask your email provider (or check their help page) for their 'IMAP server' address.",
            "Open 'Server settings' on the next screen and type that address in (the port is almost always 993).",
            "Type your full email address and password, then click Connect.",
        ),
        notes="Works with almost any email account that supports standard IMAP.",
    ),
)

PRESET_BY_ID: dict[str, ProviderPreset] = {p.id: p for p in PROVIDER_PRESETS}


def get_preset(preset_id: str) -> ProviderPreset:
    return PRESET_BY_ID.get(str(preset_id or "").strip().lower(), PRESET_BY_ID["gmail"])


def list_presets() -> list[dict]:
    return [p.to_dict() for p in PROVIDER_PRESETS]
