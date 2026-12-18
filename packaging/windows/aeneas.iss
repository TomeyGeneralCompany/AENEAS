[Setup]
AppId={{8F6D31B4-4A72-4E6B-9B7C-64F8B1A2E5C9}
AppName=AENEAS
AppVersion=1.0.0
AppVerName=AENEAS 1.0.0
AppPublisher=Tomey General Company, LLC
AppPublisherURL=https://github.com/TomeyGeneralCompany/AENEAS
AppSupportURL=https://github.com/TomeyGeneralCompany/AENEAS
AppComments=Automated Email Navigation, Extraction And Sorting
AppMutex=TomeyGeneralAeneasMutex
DefaultDirName={autopf}\AENEAS
DefaultGroupName=AENEAS
DisableProgramGroupPage=yes
LicenseFile=..\..\LICENSE
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=..\..\aeneas\brand\aeneas.ico
UninstallDisplayIcon={app}\AENEAS.exe
UninstallDisplayName=AENEAS — Email Organizer
OutputDir=..\..\artifacts
OutputBaseFilename=AENEAS-Windows-v1.0.0-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut (recommended)"; GroupDescription: "Shortcuts:"
Name: "autostart"; Description: "Start AENEAS automatically when Windows starts"; GroupDescription: "Startup:"; Flags: unchecked

[Files]
Source: "..\..\dist\AENEAS\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AENEAS"; Filename: "{app}\AENEAS.exe"
Name: "{group}\Uninstall AENEAS"; Filename: "{uninstallexe}"
Name: "{autodesktop}\AENEAS"; Filename: "{app}\AENEAS.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "AENEAS"; ValueData: """{app}\AENEAS.exe"" --no-browser"; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\AENEAS.exe"; Description: "Open AENEAS right now"; Flags: nowait postinstall skipifsilent
