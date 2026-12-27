[Setup]
AppId={{B9E7B06B-48C7-4A5D-92A2-6E0E22B7A610}
AppName=Nexus-Agent
AppVersion=0.1.0
DefaultDirName={autopf}\Nexus-Agent
DefaultGroupName=Nexus-Agent
OutputDir=dist
OutputBaseFilename=Nexus-Agent-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Files]
Source: "dist\NexusAgent\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Nexus-Agent"; Filename: "{app}\NexusAgent.exe"
Name: "{commondesktop}\Nexus-Agent"; Filename: "{app}\NexusAgent.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
