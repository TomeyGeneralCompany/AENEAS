[Setup]
AppName=WALT Mail
AppVersion=1.0.0
AppPublisher=Tomey General Company, LLC
DefaultDirName={autopf}\WALT Mail
DefaultGroupName=WALT Mail
OutputDir=..\..\artifacts
OutputBaseFilename=WALT-Mail-Windows-v1.0.0-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\..\dist\WALT-Mail\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\WALT Mail"; Filename: "{app}\WALT-Mail.exe"
Name: "{autodesktop}\WALT Mail"; Filename: "{app}\WALT-Mail.exe"

[Run]
Filename: "{app}\WALT-Mail.exe"; Description: "Launch WALT Mail"; Flags: nowait postinstall skipifsilent
