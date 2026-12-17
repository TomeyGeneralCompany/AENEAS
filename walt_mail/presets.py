"""Hardcoded IMAP provider presets and App Password helper guides.

Covers Gmail, Yahoo, Outlook / Office 365, GMX, iCloud, and Custom IMAP servers
so non-technical users can connect a mailbox without hunting for server settings.
"""
from __future__ import annotations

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
    notes: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["steps"] = list(self.steps)
        return d


PROVIDER_PRESETS: tuple[ProviderPreset, ...] = (
    ProviderPreset(
        id="gmail",
        label="Gmail / Google Workspace",
        imap_host="imap.gmail.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://myaccount.google.com/apppasswords",
        app_password_label="Open Google App Passwords",
        username_hint="you@gmail.com",
        steps=(
            "Turn on 2-Step Verification in your Google Account Security settings if it is not already enabled.",
            "Click 'Open Google App Passwords', name the app 'WALT Mail', and click Create.",
            "Copy the 16-character password Google shows (spaces are fine — WALT Mail strips them automatically) and paste it below.",
        ),
        notes="Regular Gmail account passwords do not work over IMAP; you must use a 16-character App Password.",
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
            "Sign in to your Yahoo Account Security page and verify 2-Step Verification is active.",
            "Click 'Generate app password' (or 'Generate and manage app passwords'), enter 'WALT Mail', and click Generate.",
            "Copy the generated 16-character code and paste it into the App Password field below.",
        ),
        notes="Works for @yahoo.com, @ymail.com, and @rocketmail.com mailboxes.",
    ),
    ProviderPreset(
        id="outlook",
        label="Outlook / Hotmail / Live / Office 365",
        imap_host="outlook.office365.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://account.live.com/proofs/manage/additional",
        app_password_label="Open Microsoft Security & App Passwords",
        username_hint="you@outlook.com",
        steps=(
            "Open Microsoft Additional Security Options and ensure Two-step verification is turned on.",
            "Under 'App passwords', select 'Create a new app password' to generate a dedicated IMAP password.",
            "Confirm POP and IMAP access is enabled in Outlook.com Settings -> Mail -> Sync email, then paste the password below.",
        ),
        notes="For Microsoft 365 work accounts, verify your tenant administrator has IMAP enabled.",
    ),
    ProviderPreset(
        id="gmx",
        label="GMX Mail",
        imap_host="imap.gmx.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://support.gmx.com/pop-imap/imap/index.html",
        app_password_label="Open GMX IMAP & App Password Guide",
        username_hint="you@gmx.com",
        steps=(
            "Log in to GMX webmail, open Settings -> POP3 & IMAP, check 'Enable access to this account via POP3 and IMAP', and save.",
            "If GMX 2FA is turned on, open My Account -> Security -> Application-specific passwords and create one for 'WALT Mail'.",
            "Use your full GMX email address as the username and paste your GMX password (or application-specific password) below.",
        ),
        notes="Use imap.gmx.net if your account is on gmx.de / gmx.at / gmx.ch.",
    ),
    ProviderPreset(
        id="icloud",
        label="iCloud Mail",
        imap_host="imap.mail.me.com",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="https://account.apple.com/account/manage",
        app_password_label="Open Apple Account App-Specific Passwords",
        username_hint="you@icloud.com",
        steps=(
            "Sign in at account.apple.com and go to Sign-In and Security -> App-Specific Passwords.",
            "Click '+' to generate a password labeled 'WALT Mail'.",
            "Paste the xxxx-xxxx-xxxx-xxxx password below with your full @icloud.com address.",
        ),
        notes="Apple requires an App-Specific Password for all third-party IMAP clients.",
    ),
    ProviderPreset(
        id="custom",
        label="Custom IMAP Server",
        imap_host="",
        imap_port=993,
        default_folder="INBOX",
        uses_ssl=True,
        app_password_url="",
        app_password_label="",
        username_hint="you@yourdomain.com",
        steps=(
            "Enter the IMAP4-SSL hostname and port (usually 993) provided by your email host.",
            "Use your full mailbox login username and IMAP password or provider app password.",
            "Click 'Test Connection' to verify login before saving.",
        ),
        notes="Supports any standard IMAP4-SSL (TLS) mailbox.",
    ),
)

PRESET_BY_ID: dict[str, ProviderPreset] = {p.id: p for p in PROVIDER_PRESETS}


def get_preset(preset_id: str) -> ProviderPreset:
    return PRESET_BY_ID.get(str(preset_id or "").strip().lower(), PRESET_BY_ID["gmail"])


def list_presets() -> list[dict]:
    return [p.to_dict() for p in PROVIDER_PRESETS]
