param([string]$Dir, [string]$Filter)
$hwp = New-Object -ComObject HWPFrame.HwpObject
"PID " + ((Get-Process Hwp -ErrorAction SilentlyContinue | Select-Object -Last 1).Id)
try { $hwp.RegisterModule("FilePathCheckDLL", "FilePathCheckerModule") | Out-Null } catch {}
foreach ($f in Get-ChildItem -LiteralPath $Dir -Filter $Filter) {
  $o = [IO.Path]::ChangeExtension($f.FullName, 'pdf')
  $a = $hwp.Open($f.FullName, "HWP", "forceopen:true")
  $b = $hwp.SaveAs($o, "PDF", "")
  "$($f.Name) open=$a save=$b pages=$($hwp.PageCount)"
  $hwp.Clear(1)
}
$hwp.Quit()
