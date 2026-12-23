# 한 주차를 만들고 검사까지 한다: .\run.ps1 week02
param([string]$Week)
$here = Split-Path $MyInvocation.MyCommand.Path
python "$here\make.py" $Week
& "$here\..\..\promo\render.ps1" "$here\$Week\secret.html" pdf | Out-Null
$env:PYTHONIOENCODING = "utf-8"
python -W ignore "$here\check.py" $Week
