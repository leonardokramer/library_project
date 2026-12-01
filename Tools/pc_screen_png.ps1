# Tela do computador do balcao (textura emissiva do MI_ComputerScreen / MI_PCScreen).
# Gera 2 PNGs 1024x1024 em Tools/covers: a tela do sistema (copia do WBP_LibrarySystem em 4:3) e a tela do olho
# (simbolo da capa do "Make a Wish"). A tela fica em x 0..1012, y 248..992 (o resto e preto: o mouse pad usa o
# mesmo slot de material). Rodar: powershell -File Tools/pc_screen_png.ps1
Add-Type -AssemblyName System.Drawing
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $root 'covers'
$fontDir = 'C:\Program Files\Epic Games\UE_5.8\Engine\Content\Slate\Fonts'
$pfc = New-Object System.Drawing.Text.PrivateFontCollection
$pfc.AddFontFile("$fontDir\Roboto-Bold.ttf"); $pfc.AddFontFile("$fontDir\Roboto-Regular.ttf")
$fam = $pfc.Families[0]
function F($size, $bold = $true) { New-Object System.Drawing.Font($fam, $size, $(if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }), [System.Drawing.GraphicsUnit]::Pixel) }
function C($r, $g, $b) { [System.Drawing.Color]::FromArgb(255, $r, $g, $b) }
function Br($c) { New-Object System.Drawing.SolidBrush($c) }
$W = 1012; $H = 744; $OY = 248

function NewCanvas { $bmp = New-Object System.Drawing.Bitmap(1024, 1024); $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'; $g.Clear([System.Drawing.Color]::Black)
    $g.TranslateTransform(0, $OY); $g.SetClip((New-Object System.Drawing.Rectangle(0, 0, $W, $H))); return @($bmp, $g) }

function Bevel($g, $x, $y, $w, $h, $fill, $sunken = $false) {
    $g.FillRectangle((Br $fill), $x, $y, $w, $h)
    $lt = C 255 255 255; $dk = C 96 96 96
    if ($sunken) { $t = $lt; $lt = $dk; $dk = $t }
    $g.DrawLine((New-Object System.Drawing.Pen($lt, 2)), $x, $y + 1, $x + $w, $y + 1); $g.DrawLine((New-Object System.Drawing.Pen($lt, 2)), $x + 1, $y, $x + 1, $y + $h)
    $g.DrawLine((New-Object System.Drawing.Pen($dk, 2)), $x, $y + $h - 1, $x + $w, $y + $h - 1); $g.DrawLine((New-Object System.Drawing.Pen($dk, 2)), $x + $w - 1, $y, $x + $w - 1, $y + $h)
}
$center = New-Object System.Drawing.StringFormat; $center.Alignment = 'Center'; $center.LineAlignment = 'Center'
$right = New-Object System.Drawing.StringFormat; $right.Alignment = 'Far'; $right.LineAlignment = 'Center'
$leftv = New-Object System.Drawing.StringFormat; $leftv.LineAlignment = 'Center'

# ---------- tela do sistema ----------
$bmp, $g = NewCanvas
$teal = C 0 128 128; $gray = C 192 192 192; $navy = C 0 0 128; $txt = C 20 20 20; $mid = C 110 110 110
$g.FillRectangle((Br $teal), 0, 0, $W, $H)
$wx = 22; $wy = 26; $ww = $W - 44; $wh = $H - 52
Bevel $g $wx $wy $ww $wh $gray
$g.FillRectangle((Br $navy), $wx + 4, $wy + 4, $ww - 8, 30)
$g.DrawString('Sistema de Biblioteca - Atendimento', (F 19), (Br ([System.Drawing.Color]::White)), $wx + 10, $wy + 8)
Bevel $g ($wx + $ww - 34) ($wy + 8) 24 22 $gray
$g.DrawString('X', (F 15), (Br $txt), (New-Object System.Drawing.RectangleF(($wx + $ww - 34), ($wy + 8), 24, 22)), $center)
# coluna esquerda
$lx = $wx + 12; $lw = 250; $ty = $wy + 44
$g.DrawString('BIBLIOTECA', (F 20), (Br $navy), $lx, $ty)
$g.DrawString('Atendimento ao publico', (F 12), (Br $mid), $lx, $ty + 26)
$by = $ty + 58
foreach ($b in 'LIVROS', 'CLIENTES', 'EMPRÉSTIMO', 'DEVOLUÇÃO') {
    $fill = if ($b -eq 'LIVROS') { C 255 255 255 } else { $gray }
    Bevel $g $lx $by $lw 42 $fill ($b -eq 'LIVROS')
    $g.DrawString($b, (F 16), (Br $txt), (New-Object System.Drawing.RectangleF($lx, $by, $lw, 42)), $center)
    $by += 52
}
$bot = $wy + $wh - 34
$g.DrawString('Sem pedido no balcão', (F 12), (Br $mid), $lx, $bot - 112)
Bevel $g $lx ($bot - 92) $lw 40 $gray
$g.DrawString('PEDIDO  [P]', (F 16), (Br (C 140 140 140)), (New-Object System.Drawing.RectangleF($lx, ($bot - 92), $lw, 40)), $center)
Bevel $g $lx ($bot - 44) $lw 40 $gray
$g.DrawString('SAIR  [Esc]', (F 16), (Br $txt), (New-Object System.Drawing.RectangleF($lx, ($bot - 44), $lw, 40)), $center)
# meio
$cx = $lx + $lw + 14; $cw = 360
$g.DrawString('LIVROS', (F 42), (Br $navy), ($cx - 3), ($ty - 6))
$g.DrawString('61 títulos', (F 19), (Br $mid), $cx, ($ty + 44))
$sy = $ty + 76
$g.FillRectangle((Br (C 172 172 172)), $cx, $sy, $cw, 34); $g.FillRectangle((Br ([System.Drawing.Color]::White)), $cx + 8, $sy + 7, $cw - 16, 20)
$g.DrawString('Buscar por título ou autor...', (F 12 $false), (Br (C 130 130 130)), ($cx + 11), ($sy + 9))
$sy += 42
Bevel $g $cx $sy ($cw / 2 - 4) 36 $gray; Bevel $g ($cx + $cw / 2 + 4) $sy ($cw / 2 - 4) 36 $gray
$g.DrawString('A → Z', (F 20), (Br $txt), (New-Object System.Drawing.RectangleF($cx, $sy, ($cw / 2 - 4), 36)), $center)
$g.DrawString('Z → A', (F 20), (Br $txt), (New-Object System.Drawing.RectangleF(($cx + $cw / 2 + 4), $sy, ($cw / 2 - 4), 36)), $center)
$ly = $sy + 44; $lh = $bot - $ly - 2
$g.FillRectangle((Br ([System.Drawing.Color]::White)), $cx, $ly, $cw, $lh)
$rows = @(@('A Universal Guide to Creating', 'Book Covers  -  Guides  [13]'), @('Africa  -  Vários autores', 'Magazines  [10 cópias]'),
    @('Analytic Geometry  -  Dr. C.', 'Marie Matthews · Science [47]'), @('Bring Waterproofs  -  Vários', 'autores · Magazines  [16]'),
    @('Business  -  Vários autores', 'Magazines  [16 cópias]'), @('Cats and Their Humans  -', 'Freya Malcolm · Biography'))
$ry = $ly + 6
foreach ($r in $rows) {
    if ($ry + 50 -gt $ly + $lh) { break }
    $g.DrawString($r[0], (F 17), (Br $txt), ($cx + 10), $ry); $g.DrawString($r[1], (F 17), (Br $txt), ($cx + 10), ($ry + 21))
    $ry += 52; $g.DrawLine((New-Object System.Drawing.Pen((C 170 170 170), 2)), $cx, ($ry - 4), ($cx + $cw - 12), ($ry - 4))
}
$g.FillRectangle((Br (C 200 200 200)), ($cx + $cw - 10), $ly, 10, $lh); $g.FillRectangle((Br (C 150 150 150)), ($cx + $cw - 9), ($ly + 2), 8, 60)
# direita
$rx = $cx + $cw + 12; $rw = $wx + $ww - 8 - $rx
$g.FillRectangle((Br ([System.Drawing.Color]::White)), $rx, ($wy + 38), $rw, ($wh - 72))
$g.DrawString('Selecione um livro na lista para ver os detalhes.', (F 20), (Br (C 85 85 85)), (New-Object System.Drawing.RectangleF(($rx + 14), ($wy + 54), ($rw - 28), 80)))
$g.FillRectangle((Br (C 62 84 78)), ($rx + 14), ($wy + 240), ($rw - 28), ($wh - 300))
# barra de status
$g.DrawLine((New-Object System.Drawing.Pen((C 128 128 128), 2)), $wx + 4, ($wy + $wh - 30), ($wx + $ww - 4), ($wy + $wh - 30))
$g.DrawString('Pronto', (F 13), (Br $txt), (New-Object System.Drawing.RectangleF(($wx + 10), ($wy + $wh - 28), 200, 24)), $leftv)
$g.DrawString('Biblioteca Municipal  |  Balcao 1', (F 13), (Br $txt), (New-Object System.Drawing.RectangleF(($wx + 10), ($wy + $wh - 28), ($ww - 20), 24)), $right)
$g.Dispose(); $bmp.Save((Join-Path $out 'T_PCScreen_System.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()

# ---------- tela do olho ----------
$bmp, $g = NewCanvas
$g.FillRectangle((Br (C 6 2 2)), 0, 0, $W, $H)
$rnd = New-Object System.Random 7
for ($i = 0; $i -lt 4000; $i++) { $v = $rnd.Next(6, 26); $g.FillRectangle((Br (C $v ([int]($v / 3)) ([int]($v / 3)))), $rnd.Next(0, $W), $rnd.Next(0, $H), 2, 2) }
$cov = [System.Drawing.Bitmap]::FromFile((Join-Path $out 'T_BookWish_Title.png'))
$src = New-Object System.Drawing.Rectangle(300, 755, 235, 122)
$dw = 760; $dh = [int]($dw * 122 / 235); $dx = [int](($W - $dw) / 2); $dy = [int](($H - $dh) / 2)
# brilho: copias maiores e transparentes
$ia = New-Object System.Drawing.Imaging.ImageAttributes
foreach ($k in 3, 2, 1) {
    $cm = New-Object System.Drawing.Imaging.ColorMatrix; $cm.Matrix00 = 1.6; $cm.Matrix11 = 0.4; $cm.Matrix22 = 0.4; $cm.Matrix33 = 0.10
    $ia.SetColorMatrix($cm); $p = 18 * $k
    $g.DrawImage($cov, (New-Object System.Drawing.Rectangle(($dx - $p), ($dy - $p / 2), ($dw + 2 * $p), ($dh + $p))), 300, 755, 235, 122, 'Pixel', $ia)
}
$cm = New-Object System.Drawing.Imaging.ColorMatrix; $cm.Matrix00 = 1.7; $cm.Matrix11 = 0.5; $cm.Matrix22 = 0.5; $cm.Matrix33 = 1
$ia.SetColorMatrix($cm)
$g.DrawImage($cov, (New-Object System.Drawing.Rectangle($dx, $dy, $dw, $dh)), 300, 755, 235, 122, 'Pixel', $ia)
$cov.Dispose()
# linhas de varredura e faixas de interferencia
for ($y = 0; $y -lt $H; $y += 4) { $g.FillRectangle((Br ([System.Drawing.Color]::FromArgb(70, 0, 0, 0))), 0, $y, $W, 2) }
foreach ($y in 140, 412, 600) { $g.FillRectangle((Br ([System.Drawing.Color]::FromArgb(40, 255, 60, 60))), 0, $y, $W, $rnd.Next(3, 9)) }
$g.Dispose(); $bmp.Save((Join-Path $out 'T_PCScreen_Eye.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
'ok'
