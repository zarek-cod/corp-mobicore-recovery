[Setup]
AppName=MobiCore WizardLog compile check
AppVersion=1.0.2
DefaultDirName={tmp}\MobiCoreWizardLogCheck
PrivilegesRequired=lowest
Uninstallable=no
Output=no

[Code]
#include "..\..\recovered-source\installer-pascal\WizardLog.pas"

procedure InitializeWizard;
var
  Log: TMemo;
begin
  Log := TMemo.Create(WizardForm);
  AddLog(Log, 'Compile check');
end;
