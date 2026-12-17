[Setup]
AppName=AENEAS
AppVersion=1.0.0
AppPublisher=Tomey General Company, LLC
AppComments=Automated Email Navigation, Extraction And Sorting
DefaultDirName={autopf}\AENEAS
DefaultGroupName=AENEAS
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=..\..\aeneas\brand\aeneas.ico
UninstallDisplayIcon={app}\AENEAS.exe
OutputDir=..\..\artifacts
OutputBaseFilename=AENEAS-Windows-v1.0.0-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut (recommended)"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\..\dist\AENEAS\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AENEAS"; Filename: "{app}\AENEAS.exe"; IconFilename: "{app}\_internal\aeneas\brand\aeneas.ico"
Name: "{autodesktop}\AENEAS"; Filename: "{app}\AENEAS.exe"; IconFilename: "{app}\_internal\aeneas\brand\aeneas.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AENEAS.exe"; Description: "Open AENEAS right now"; Flags: nowait postinstall skipifsilent
