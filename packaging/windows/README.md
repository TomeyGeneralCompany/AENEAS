# AENEAS Windows Wrapper (Setup `.exe`, Portable `.zip`, & Microsoft Store `.msix`)

Native Windows 10 / 11 desktop wrapper for **AENEAS — Automated Email Navigation, Extraction And Sorting** (`TomeyGeneralCompany.AENEAS`) by Tomey General Company, LLC:

- Self-contained `AENEAS.exe` (PyInstaller `--onedir` bundle with embedded `aeneas.ico` and Windows PE version metadata — no Python installation required by end users)
- Dedicated borderless desktop app window (automatically uses Microsoft Edge or Google Chrome `--app=` mode, falling back cleanly to the default Windows browser)
- Modern Inno Setup wizard installer (`AENEAS-Windows-v1.0.0-Setup.exe`) with Desktop shortcut, Start Menu entry, optional "Start at Windows sign-in", and clean `AppMutex` upgrade handling
- Portable archive (`AENEAS-Windows-v1.0.0-Portable.zip`) for USB/no-install use
- Microsoft Store **MSIX** manifest (`AppxManifest.xml`) ready for `makeappx.exe` / Partner Center submission
- Local SQLite inbox & credentials stored cleanly under `%LOCALAPPDATA%\AENEAS`

## Build on Windows (PowerShell)

From the repository root:

```powershell
.\packaging\windows\build-windows.ps1
```

Outputs in `artifacts\`:
1. **`AENEAS-Windows-v1.0.0-Setup.exe`** — Standard Windows installer (requires Inno Setup `iscc` in `PATH`)
2. **`AENEAS-Windows-v1.0.0-Portable.zip`** — Standalone portable folder (`AENEAS.exe`)
3. **`AENEAS-Windows-v1.0.0.msix`** — Built when `-BuildMsix` is passed and Windows SDK `makeappx.exe` is installed

## Optional: Authenticode Code Signing & MSIX Build

```powershell
.\packaging\windows\build-windows.ps1 -BuildMsix -CertThumbprint "YOUR_CODE_SIGN_THUMBPRINT"
```
