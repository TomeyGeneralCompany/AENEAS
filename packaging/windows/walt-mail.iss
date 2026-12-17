[Setup]
AppName=WALT Mail
AppVersion=1.0.0
AppPublisher=Tomey General Company, LLC
DefaultDirName={autopf}\WALT Mail
DefaultGroupName=WALT Mail
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\..\artifacts
OutputBaseFilename=WALT-Mail-Windows-v1.0.0-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut (recommended)"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\..\dist\WALT-Mail\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\WALT Mail"; Filename: "{app}\WALT-Mail.exe"
Name: "{autodesktop}\WALT Mail"; Filename: "{app}\WALT-Mail.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\WALT-Mail.exe"; Description: "Open WALT Mail right now"; Flags: nowait postinstall skipifsilent
