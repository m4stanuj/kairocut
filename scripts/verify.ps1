$checks = @(
  @{ name = "yt-dlp"; cmd = { Get-Command yt-dlp -ErrorAction SilentlyContinue } },
  @{ name = "ffmpeg"; cmd = { Get-Command ffmpeg -ErrorAction SilentlyContinue } },
  @{ name = "ffprobe"; cmd = { Get-Command ffprobe -ErrorAction SilentlyContinue } },
  @{ name = "whisperx"; cmd = { Test-Path "$env:USERPROFILE\.gemini\antigravity-ide\scratch\mcp-servers\whisperx-env\.venv\Scripts\whisperx.exe" } }
)

foreach ($c in $checks) {
  $ok = [bool](& $c.cmd)
  Write-Output ("{0,-12} : {1}" -f $c.name, $(if ($ok) { "OK" } else { "MISSING" }))
}

$skillsDir = "$env:USERPROFILE\.gemini\config\skills"
$skillNames = @("ffmpeg-skill","ghost-editor","claude-shorts","hyperframes","motion-skills","claude-code-video-toolkit","awesome-claude-video-skills","remotion-captions")
foreach ($s in $skillNames) {
  $ok = Test-Path (Join-Path $skillsDir $s)
  Write-Output ("skill/{0,-28} : {1}" -f $s, $(if ($ok) { "OK" } else { "MISSING" }))
}
