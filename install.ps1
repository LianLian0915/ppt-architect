param(
    [ValidateSet("all", "agy", "codex", "project")]
    [string]$Target = "all",
    [string]$AgySkillsDir = $(Join-Path $HOME ".gemini\config\skills"),
    [string]$CodexSkillsDir = $(Join-Path $HOME ".codex\skills")
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillName = "ppt-architect"

function Install-SkillTo($DestDir) {
    $RefsDest = Join-Path $DestDir "references"
    $AssetsDest = Join-Path $DestDir "assets"
    $ScriptsDest = Join-Path $DestDir "scripts"
    New-Item -ItemType Directory -Force -Path $RefsDest | Out-Null
    New-Item -ItemType Directory -Force -Path $AssetsDest | Out-Null
    New-Item -ItemType Directory -Force -Path $ScriptsDest | Out-Null
    Copy-Item -Force (Join-Path $ScriptDir "SKILL.md") (Join-Path $DestDir "SKILL.md")
    Copy-Item -Force (Join-Path $ScriptDir "README.md") (Join-Path $DestDir "README.md")
    foreach ($File in @("TODOList.md", "DESIGN.md", "requirements.txt")) {
        Copy-Item -Force (Join-Path $ScriptDir $File) $DestDir
    }
    foreach ($Folder in @("references", "assets", "schemas", "preferences")) {
        $Dest = Join-Path $DestDir $Folder
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
        Copy-Item -Recurse -Force (Join-Path $ScriptDir "$Folder\*") $Dest
    }
    $Examples = Join-Path $DestDir "tests"
    New-Item -ItemType Directory -Force -Path $Examples | Out-Null
    Copy-Item -Force (Join-Path $ScriptDir "tests\*.json") $Examples
    Copy-Item -Force (Join-Path $ScriptDir "scripts\*.py") $ScriptsDest
    Write-Host "[OK] 已安装 $SkillName (0.20.0) 到: $DestDir" -ForegroundColor Green
}

switch ($Target) {
    "agy" {
        Install-SkillTo (Join-Path $AgySkillsDir $SkillName)
    }
    "codex" {
        Install-SkillTo (Join-Path $CodexSkillsDir $SkillName)
    }
    "project" {
        Install-SkillTo (Join-Path (Get-Location) ".agent\skills\$SkillName")
        Install-SkillTo (Join-Path (Get-Location) ".codex\skills\$SkillName")
    }
    "all" {
        Install-SkillTo (Join-Path $AgySkillsDir $SkillName)
        Install-SkillTo (Join-Path $CodexSkillsDir $SkillName)
    }
}

Write-Host "安装完成！重启或新建会话即可使用 $SkillName 技能。" -ForegroundColor Cyan
