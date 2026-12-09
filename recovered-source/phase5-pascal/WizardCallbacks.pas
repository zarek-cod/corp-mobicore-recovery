{ Recovered wizard callbacks. The surrounding script supplies SelectAction,
  ApplyLanguage, SyncCheckboxes and the controls corresponding to IFPS globals. }

procedure ShowLanguageSwitcher(Visible: Boolean);
begin
  LanguageSwitcher.Visible := Visible;
end;

procedure SetUiLanguage(NewLanguage: Integer);
begin
  if CurrentUiLanguage = NewLanguage then
    Exit;
  CurrentUiLanguage := NewLanguage;
  ApplyLanguage;
end;

procedure LangViClick(Sender: TObject);
begin
  SetUiLanguage(0);
end;

procedure LangEnClick(Sender: TObject);
begin
  SetUiLanguage(1);
end;

procedure LangEsClick(Sender: TObject);
begin
  SetUiLanguage(2);
end;

procedure LangPtClick(Sender: TObject);
begin
  SetUiLanguage(3);
end;

procedure ActionInstallClick(Sender: TObject);
begin
  SelectAction(0);
end;

procedure ActionRepairClick(Sender: TObject);
begin
  SelectAction(1);
end;

procedure ActionUninstallClick(Sender: TObject);
begin
  SelectAction(2);
end;

procedure DesktopShortcutLabelClick(Sender: TObject);
begin
  DesktopShortcutCheckbox.Checked := not DesktopShortcutCheckbox.Checked;
  SyncCheckboxes;
end;

procedure LaunchAppLabelClick(Sender: TObject);
begin
  LaunchAppCheckbox.Checked := not LaunchAppCheckbox.Checked;
  SyncCheckboxes;
end;

procedure CancelButtonClick(PageID: Integer; var Cancel, Confirm: Boolean);
begin
  Confirm := False;
  Cancel := True;
end;
