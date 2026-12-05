$ErrorActionPreference = "Stop"
$skillsDir = "$env:USERPROFILE\.gemini\config\skills"
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null

$repos = @(
  @{ name = "ffmpeg-skill"; url = "https://github.com/kajisho5/ffmpeg-skill.git" },
  @{ name = "ghost-editor"; url = "https://github.com/kurbaitaev/ghost-editor.git" },
  @{ name = "claude-shorts"; url = "https://github.com/agricidaniel/claude-shorts.git" },
  @{ name = "hyperframes"; url = "https://github.com/heygen-com/hyperframes.git" },
  @{ name = "motion-skills"; url = "https://github.com/iart-ai/motion-skills.git" },
  @{ name = "threejs-skills"; url = "https://github.com/cloudai-x/threejs-skills.git" },
  @{ name = "claude-code-video-toolkit"; url = "https://github.com/digitalsamba/claude-code-video-toolkit.git" },
  @{ name = "awesome-claude-video-skills"; url = "https://github.com/zhuyansen/awesome-claude-video-skills.git" }
)

$tmp = Join-Path $env:TEMP "m4st_video_stack_install"
Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $tmp | Out-Null

foreach ($r in $repos) {
  $dest = Join-Path $tmp $r.name
  git clone --depth 1 -q $r.url $dest
  $out = Join-Path $skillsDir $r.name
  if (-not (Test-Path $out)) {
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    Copy-Item "$dest\*" $out -Recurse -Force -Exclude ".git"
    Write-Output "Installed $($r.name)"
  } else {
    Write-Output "Already present: $($r.name)"
  }
}
Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
Write-Output "Run .\scripts\verify.ps1 to check all binaries & skills."
