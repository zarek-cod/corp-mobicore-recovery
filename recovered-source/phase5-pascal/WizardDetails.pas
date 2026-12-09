{ Recovered wizard details. The host supplies CurrentUiLanguage,
  DiskAvailableMb, DiskRequiredMb, DiskDriveName, both checkboxes and their
  bitmap controls. PaintCheckbox uses the bitmaps extracted by the wizard. }

function T4(Vietnamese, English, Spanish, Portuguese: String): String;
begin
  case CurrentUiLanguage of
    1: Result := English;
    2: Result := Spanish;
    3: Result := Portuguese;
  else
    Result := Vietnamese;
  end;
end;

procedure DetectUiLanguage;
var
  OverrideLanguage: String;
  PrimaryLanguage: Word;
begin
  OverrideLanguage := Lowercase(ExpandConstant('{param:UILANG|}'));
  if OverrideLanguage = 'vi' then
    CurrentUiLanguage := 0
  else if OverrideLanguage = 'en' then
    CurrentUiLanguage := 1
  else if OverrideLanguage = 'es' then
    CurrentUiLanguage := 2
  else if OverrideLanguage = 'pt' then
    CurrentUiLanguage := 3
  else
  begin
    PrimaryLanguage := GetUILanguage and $03FF;
    case PrimaryLanguage of
      10: CurrentUiLanguage := 2;
      22: CurrentUiLanguage := 3;
      42: CurrentUiLanguage := 0;
    else
      CurrentUiLanguage := 1;
    end;
  end;
end;

function DiskDetailsText: String;
var
  TextTemplate: String;
begin
  TextTemplate := T4(
    'Ổ %s còn %d MB (cần ít nhất %d MB trống)',
    'Drive %s has %d MB free (at least %d MB needed)',
    'La unidad %s tiene %d MB libres (se requieren al menos %d MB)',
    'A unidade %s tem %d MB livres (mínimo de %d MB necessários)');
  Result := Format(TextTemplate, [DiskDriveName, DiskAvailableMb, DiskRequiredMb]);
end;

procedure PaintCheckbox(Image: TBitmapImage; Checked: Boolean);
begin
  if Image = nil then
    Exit;
  if Checked then
    Image.Bitmap.LoadFromFile(ExpandConstant('{tmp}\check_on.bmp'))
  else
    Image.Bitmap.LoadFromFile(ExpandConstant('{tmp}\check_off.bmp'));
end;

procedure SyncCheckboxes;
begin
  if DesktopShortcutCheckbox <> nil then
    PaintCheckbox(DesktopShortcutCheckboxImage, DesktopShortcutCheckbox.Checked);
  if LaunchAppCheckbox <> nil then
    PaintCheckbox(LaunchAppCheckboxImage, LaunchAppCheckbox.Checked);
end;
