param(
    [ValidateSet("all", "agy", "codex", "project")]
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillName = "ppt-architect"

function Install-SkillTo($DestDir) {
    $AssetsDest = Join-Path $DestDir "assets"
    $ScriptsDest = Join-Path $DestDir "scripts"
    New-Item -ItemType Directory -Force -Path $AssetsDest | Out-Null
    New-Item -ItemType Directory -Force -Path $ScriptsDest | Out-Null
    Copy-Item -Force (Join-Path $ScriptDir "SKILL.md") (Join-Path $DestDir "SKILL.md")
    Copy-Item -Force (Join-Path $ScriptDir "assets\template.html") (Join-Path $AssetsDest "template.html")
    Copy-Item -Force (Join-Path $ScriptDir "scripts\qa_check_pptx.py") (Join-Path $ScriptsDest "qa_check_pptx.py")
    Write-Host "[OK] 已安装 $SkillName 到: $DestDir" -ForegroundColor Green
}

switch ($Target) {
    "agy" {
        Install-SkillTo (Join-Path $HOME ".gemini\antigravity\skills\$SkillName")
    }
    "codex" {
        Install-SkillTo (Join-Path $HOME ".codex\skills\$SkillName")
    }
    "project" {
        Install-SkillTo (Join-Path (Get-Location) ".agent\skills\$SkillName")
        Install-SkillTo (Join-Path (Get-Location) ".codex\skills\$SkillName")
    }
    "all" {
        Install-SkillTo (Join-Path $HOME ".gemini\antigravity\skills\$SkillName")
        Install-SkillTo (Join-Path $HOME ".codex\skills\$SkillName")
    }
}

Write-Host "安装完成！重启或新建会话即可使用 $SkillName 技能。" -ForegroundColor Cyan
