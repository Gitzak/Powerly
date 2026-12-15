[Setup]
AppId=PyNotifPower
AppName=Powerly
AppVersion=1.2.0
LanguageDetectionMethod=uilanguage
UsePreviousLanguage=no
ShowLanguageDialog=no
DefaultDirName={localappdata}\Programs\Powerly
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=Powerly-Setup
UninstallDisplayIcon={app}\Powerly.exe
WizardStyle=modern
Compression=lzma2/fast
SolidCompression=yes
[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
[CustomMessages]
en.OpenPowerly=Open Powerly
fr.OpenPowerly=Ouvrir Powerly
[Files]
Source: "dist\Powerly\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "{localappdata}\PyNotifPower\settings.ini"; DestDir: "{localappdata}\Powerly"; Flags: external onlyifdoesntexist skipifsourcedoesntexist uninsneveruninstall
[InstallDelete]
Type: files; Name: "{userprograms}\PyNotifPower.lnk"
Type: files; Name: "{app}\PyNotifPower.exe"
[Icons]
Name: "{userprograms}\Powerly"; Filename: "{app}\Powerly.exe"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Powerly"; ValueData: """{app}\Powerly.exe"" --tray"; Flags: uninsdeletevalue; Check: EnableStartup
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "PyNotifPower"; Flags: deletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "Powerly"; Flags: uninsdeletevalue
[Run]
Filename: "{app}\Powerly.exe"; Description: "{cm:OpenPowerly}"; Flags: nowait postinstall skipifsilent
[UninstallRun]
Filename: "{app}\Powerly.exe"; Parameters: "--quit"; Flags: runhidden waituntilterminated skipifdoesntexist
[Code]
function EnableStartup: Boolean;
begin
  Result := (not RegKeyExists(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\PyNotifPower_is1'))
    or RegValueExists(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'PyNotifPower')
    or RegValueExists(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'Powerly');
end;
