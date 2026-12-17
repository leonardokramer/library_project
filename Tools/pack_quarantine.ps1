# Move para uma quarentena FORA do projeto os arquivos dos pacotes de terceiros que nada usa.
# A lista do que fica e Saved/audit_reach.txt (gerada por Tools/audit_all_unused.py com o editor aberto).
# Rode SO com o editor FECHADO. Sem -Apply e uma simulacao (so conta).
# Uso: powershell -File Tools/pack_quarantine.ps1 [-Apply] [-Dest <pasta>]
# Para desfazer: mova o conteudo de <Dest>\Content de volta para Content\ (mesmas pastas).
param([switch]$Apply, [string]$Dest = 'C:\Users\krame\LibraryQuarantine_2026-12-17')
$proj = Split-Path $PSScriptRoot -Parent
$content = Join-Path $proj 'Content'
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { Write-Error 'Feche o Unreal antes.'; exit 1 }
$reach = @{}
Get-Content (Join-Path $proj 'Saved\audit_reach.txt') | ForEach-Object { $reach[$_.Trim().ToLower()] = $true }
# Pacotes revisados em 2026-12-17. Ficam de fora: ModularBuildingSet (kit inteiro), DoubleTriangle (town_shops copia
# o mapa de demonstracao), LIGHTING, Trash, MERIDIAN, Fab, MetaHumans, Stationer.
$packs = 'Signage', 'REALISTIC_MATERIALS', 'DECALS', 'Vehicles', 'IndustrialPark_Meshingun'
# Pastas citadas pelos Tools/*.py: nunca mover
$protect = '/game/vehicles/vol4_retrocars/meshes/', '/game/industrialpark_meshingun/environment/asset/mesh/props/',
           '/game/industrialpark_meshingun/environment/naniteFoliage/mesh/'.ToLower(), '/game/decals/vol4_decay/',
           '/game/decals/vol5_grunge/', '/game/decals/vol2_streetsroads/materials/mi_decal_damagedroad_',
           '/game/realistic_materials/vol6_roadsidewalk/materials/'
$n = 0; $bytes = 0; $kept = 0
foreach ($p in $packs) {
    $root = Join-Path $content $p
    if (-not (Test-Path $root)) { continue }
    Get-ChildItem $root -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($content.Length).Replace('\', '/')
        $pkg = ('/Game' + ($rel -replace '\.(uasset|umap|uexp|ubulk|uptnl)$', '')).ToLower()
        $prot = $false; foreach ($x in $protect) { if ($pkg.StartsWith($x)) { $prot = $true; break } }
        if ($reach.ContainsKey($pkg) -or $prot) { $kept++ }
        else {
            $n++; $bytes += $_.Length
            if ($Apply) {
                $to = Join-Path (Join-Path $Dest 'Content') $_.FullName.Substring($content.Length + 1)
                New-Item -ItemType Directory -Force (Split-Path $to -Parent) | Out-Null
                Move-Item $_.FullName $to
            }
        }
    }
    if ($Apply) {
        Get-ChildItem $root -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending |
            Where-Object { -not (Get-ChildItem $_.FullName -Force) } | Remove-Item -Force
    }
}
'{0} arquivos mantidos; {1} {2} ({3:N2} GB)' -f $kept, $n, $(if ($Apply) { "movidos para $Dest" } else { 'seriam movidos' }), ($bytes / 1GB)
