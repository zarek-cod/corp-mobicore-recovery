{ Transcribed from IFPS procedure 10, ADDLOG, with 47 instructions. }

procedure AddLog(Log: TMemo; MessageText: String);
begin
  while Log.Lines.Count >= 8 do
    Log.Lines.Delete(0);
  Log.Lines.Add(MessageText);
end;
