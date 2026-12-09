{ Reconstructed from the IFPS export ISUNDERPROGRAMFILES. }

function IsUnderProgramFiles(const InstallPath: String): Boolean;
var
  NormalizedPath: String;
begin
  NormalizedPath := Lowercase(AddBackslash(Trim(InstallPath)));
  Result := Pos(Lowercase(AddBackslash(ExpandConstant('{commonpf64}'))), NormalizedPath) = 1;
  if not Result then
    Result := Pos(Lowercase(AddBackslash(ExpandConstant('{commonpf32}'))), NormalizedPath) = 1;
end;
