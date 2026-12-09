[Setup]
AppName=ARMY KPI
AppVersion=1.0 RC
DefaultDirName={localappdata}\Programs\ARMY KPI
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=installer
OutputBaseFilename=ARMY_KPI_Windows_x64_Setup
[Files]
Source: "dist\ARMY_KPI\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{userprograms}\ARMY KPI"; Filename: "{app}\ARMY_KPI.exe"
