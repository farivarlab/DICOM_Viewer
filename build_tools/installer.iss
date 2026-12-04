#ifndef AppVersion
  #error AppVersion must be supplied by the build script
#endif
#ifndef ProjectRoot
  #error ProjectRoot must be supplied by the build script
#endif
#define Payload ProjectRoot + "\dist\Nyxel-" + AppVersion + "-portable-win64"

[Setup]
AppId={{6B4D7316-9954-49B3-84B7-363913BF6EE8}
AppName=Nyxel DICOM Viewer
AppVersion={#AppVersion}
AppVerName=Nyxel DICOM Viewer {#AppVersion}
; Without this, Setup.exe's file properties show no version.
VersionInfoVersion={#AppVersion}
AppPublisherURL=https://github.com/farivarlab/DICOM_Viewer
AppSupportURL=https://github.com/farivarlab/DICOM_Viewer/issues
AppUpdatesURL=https://github.com/farivarlab/DICOM_Viewer/releases
DefaultDirName={localappdata}\Programs\Nyxel
DefaultGroupName=Nyxel DICOM Viewer
; Upgrades from Lumen (same AppId) stay in their folder but get the new Start menu entry.
UsePreviousGroup=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#ProjectRoot}\dist
OutputBaseFilename=Nyxel-{#AppVersion}-Setup-win64
SetupIconFile={#ProjectRoot}\build\release_materials\nyxel.ico
UninstallDisplayIcon={app}\Nyxel.exe
LicenseFile={#ProjectRoot}\LICENSE
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
Uninstallable=yes
UninstallDisplayName=Nyxel DICOM Viewer

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked

[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Excludes: "\.nyxel-settings.ini,\.nyxel-annotations\*,\.lumen-settings.ini,\.lumen-annotations\*,\.cache\*"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; Versions before 0.4.1 installed an editable logo.svg; the logo is now built in.
Type: files; Name: "{app}\logo.svg"
; Versions before 0.5.0 were called Lumen. Nyxel renames their settings and annotations
; on first start; the old program and shortcuts go here.
Type: files; Name: "{app}\Lumen.exe"
Type: filesandordirs; Name: "{autoprograms}\Lumen DICOM Viewer"
Type: files; Name: "{autodesktop}\Lumen DICOM Viewer.lnk"

[Icons]
Name: "{group}\Nyxel DICOM Viewer"; Filename: "{app}\Nyxel.exe"; WorkingDir: "{app}"
Name: "{group}\Uninstall Nyxel"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Nyxel DICOM Viewer"; Filename: "{app}\Nyxel.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Nyxel.exe"; Description: "Open Nyxel DICOM Viewer"; Flags: nowait postinstall skipifsilent unchecked

[UninstallDelete]
Type: files; Name: "{app}\.nyxel-settings.ini"
Type: files; Name: "{app}\.lumen-settings.ini"
Type: files; Name: "{app}\.cache\icons\app*.ico"
Type: dirifempty; Name: "{app}\.cache\icons"
Type: dirifempty; Name: "{app}\.cache"
Type: dirifempty; Name: "{app}"
