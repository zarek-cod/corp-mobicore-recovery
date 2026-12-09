{ Reconstructed from CHECKFREEDISKSPACE, IFPS procedure 83. }

function CheckFreeDiskSpace(const InstallPath: String;
  var AvailableMb, RequiredMb: Integer; var Drive: String): Boolean;
var
  FreeBytes, TotalBytes: Int64;
  DriveRoot: String;
begin
  RequiredMb := 250;
  Drive := ExtractFileDrive(InstallPath);
  if Drive = '' then
    Drive := 'C:';
  DriveRoot := AddBackslash(Drive);

  if ExpandConstant('{param:SIMULATE_DISK_ERROR|0}') = '1' then begin
    AvailableMb := 85;
    Result := False;
    Exit;
  end;

  if GetSpaceOnDisk64(DriveRoot, FreeBytes, TotalBytes) then
    AvailableMb := FreeBytes div 1048576
  else
    AvailableMb := 99999;
  Result := AvailableMb >= RequiredMb;
end;
