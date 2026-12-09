{ Reconstructed from IFPS build 23, procedure indexes 58, 70 and 176.
  The two wizard predicates take observed UI state as inputs. }

function HasUnsafePathChars(const Path: String): Boolean;
var
  Index: Integer;
begin
  Result := False;
  for Index := 1 to Length(Path) do begin
    case Path[Index] of
      '"', '&', '|', '<', '>', '^', '%': begin
        Result := True;
        Exit;
      end;
    end;
  end;
end;

function ShouldSkipRecoveredPage(PageID: Integer;
  HasCustomPage: Boolean; CustomPageID: Integer): Boolean;
begin
  Result := (PageID = 6) or (PageID = 9) or (PageID = 8) or (PageID = 10);
  if (not Result) and HasCustomPage then
    Result := PageID = CustomPageID;
end;

function ShouldCreateRecoveredDesktopShortcut(Silent, AutoUpdate,
  TaskSelected, ShortcutExists, HasCheckbox, CheckboxChecked: Boolean): Boolean;
begin
  if Silent then
    Result := TaskSelected or (AutoUpdate and ShortcutExists)
  else if HasCheckbox then
    Result := CheckboxChecked
  else
    Result := True;
end;
