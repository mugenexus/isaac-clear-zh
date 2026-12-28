param(
    [ValidateSet('Check', 'MenusOff', 'MenusOn')]
    [string]$Action = 'Check',
    [string]$ModsPath = 'C:\Program Files (x86)\Steam\steamapps\common\The Binding of Isaac Rebirth\mods'
)

$ErrorActionPreference = 'Stop'
if (!(Test-Path -LiteralPath $ModsPath)) {
    throw "未找到 mods 目录: $ModsPath。请通过 -ModsPath 指定以撒的 mods 路径。"
}
$root = Join-Path $ModsPath 'clear_zh'
$on = Join-Path $root 'resources-repentogon\gfx\ui'
$off = Join-Path $root 'clearzh-disabled-ui'
$report = Join-Path $PSScriptRoot 'conflicts.txt'

if ($Action -ne 'Check') {
    if (Get-Process isaac-ng -ErrorAction SilentlyContinue) { throw '请先退出以撒。' }
    if ($Action -eq 'MenusOff') { $src = $on; $dst = $off } else { $src = $off; $dst = $on }
    if (!(Test-Path -LiteralPath (Join-Path $src 'main menu\clearzh_menu.png')) -or (Test-Path -LiteralPath $dst)) {
        throw '菜单状态与预期不符，未改动。'
    }
    $current = Get-Item -LiteralPath $src
    if ($current.FullName -ne $src -or $current.LinkType -or (Get-ChildItem -LiteralPath $src -Recurse -Attributes ReparsePoint)) {
        throw '目录包含链接，未移动。'
    }
    $allowed = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'menu-files.txt')
    $files = Get-ChildItem -LiteralPath $src -Recurse -File | ForEach-Object { $_.FullName.Substring($src.Length + 1) }
    if (Compare-Object $allowed $files) { throw '发现额外或缺少的文件，未移动。' }
    Move-Item -LiteralPath $src -Destination $dst
}

$owners = @{}
foreach ($dir in Get-ChildItem -LiteralPath $ModsPath -Directory) {
    if ((Test-Path -LiteralPath (Join-Path $dir.FullName 'disable.it')) -or $dir.LinkType) { continue }
    foreach ($part in 'resources', 'resources-dlc3', 'resources-repentogon') {
        $folder = Join-Path $dir.FullName $part
        if (!(Test-Path -LiteralPath $folder)) { continue }
        foreach ($f in Get-ChildItem -LiteralPath $folder -Recurse -File) {
            $key = $f.FullName.Substring($folder.Length + 1)
            if ($key -notmatch '^(font|gfx\\ui)\\') { continue }
            $owners[$key] = @($owners[$key]) + $dir.Name | Where-Object { $_ } | Sort-Object -Unique
        }
    }
}

$lines = @(
    'Clear Chinese 资源检查  ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')
    '高清菜单已启用 ' + (Test-Path -LiteralPath $on)
    '同路径代表潜在覆盖，不能单凭文件名判定实际加载顺序。'
    foreach ($key in $owners.Keys | Sort-Object) {
        $names = @($owners[$key])
        if ($names.Count -lt 2 -or $names -notcontains 'clear_zh') { continue }
        $kind = if ($names.Count -eq 2 -and $names -contains 'rgon_cn_rep+_3630337418') { '官中预期重叠' } else { '需检查' }
        "$kind  $key  $($names -join ', ')"
    }
)
$lines | Set-Content -LiteralPath $report -Encoding utf8
$lines
