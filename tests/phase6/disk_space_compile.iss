[Setup]
AppName=MobiCore installer routine compile check
AppVersion=1.0.2
DefaultDirName={tmp}\MobiCoreDiskSpaceCompileCheck
PrivilegesRequired=lowest
Uninstallable=no
Output=no

[Code]
#include "..\..\recovered-source\phase6-pascal\DiskSpaceCheck.pas"
#include "..\..\recovered-source\phase6-pascal\InstallPathClass.pas"

function InitializeSetup(): Boolean;
var
  AvailableMb, RequiredMb: Integer;
  Drive: String;
begin
  Result := IsUnderProgramFiles(ExpandConstant('{commonpf32}')) and
    CheckFreeDiskSpace(ExpandConstant('{app}'), AvailableMb, RequiredMb, Drive);
end;
