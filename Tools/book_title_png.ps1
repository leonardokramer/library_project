# Generates transparent cover-title overlays (832x1282). Run: powershell -File book_title_png.ps1
Add-Type -AssemblyName System.Drawing
$W = 832; $H = 1282
$outDir = Join-Path $PSScriptRoot 'covers'
New-Item -ItemType Directory -Force $outDir | Out-Null

function New-Canvas {
    $bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::Transparent)
    $g.SmoothingMode = 'AntiAlias'
    $g.TextRenderingHint = 'AntiAliasGridFit'
    return @($bmp, $g)
}

function Get-FitFont($g, $lines, $size, $style) {
    while ($true) {
        $f = New-Object System.Drawing.Font('Georgia', [single]$size, $style, [System.Drawing.GraphicsUnit]::Pixel)
        $max = 0
        foreach ($l in $lines) { $m = $g.MeasureString($l, $f).Width; if ($m -gt $max) { $max = $m } }
        if ($max -le ($W - 140) -or $size -le 20) { return $f }
        $f.Dispose(); $size -= 2
    }
}

# Draws title block, rule, author; returns y after author
function Draw-Block($g, $color, $lines, $titleSize, $author) {
    $brush = New-Object System.Drawing.SolidBrush($color)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = 'Center'
    $tf = Get-FitFont $g $lines $titleSize ([System.Drawing.FontStyle]::Bold)
    $lh = $tf.GetHeight($g) * 0.98
    $total = $lh * $lines.Count
    $y = 470 - $total / 2
    foreach ($l in $lines) {
        $r = New-Object System.Drawing.RectangleF(0, $y, $W, ($lh + 10))
        $g.DrawString($l, $tf, $brush, $r, $sf)
        $y += $lh
    }
    $ruleY = $y + 40
    $g.FillRectangle($brush, ($W - 260) / 2, $ruleY, 260, 3)
    $af = New-Object System.Drawing.Font('Georgia', [single]40, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
    $ay = $ruleY + 3 + 35
    $g.DrawString($author, $af, $brush, (New-Object System.Drawing.RectangleF(0, $ay, $W, 60)), $sf)
    return ($ay + $af.GetHeight($g))
}

# ---------- 1) Make a Wish ----------
$c = New-Canvas; $bmp = $c[0]; $g = $c[1]
$red = [System.Drawing.Color]::FromArgb(255, 150, 18, 18)
$yEnd = Draw-Block $g $red @('MAKE A', 'WISH') 96 'THE OBSERVER'
$cx = $W / 2; $cy = $yEnd + 70 + 45
$pen = New-Object System.Drawing.Pen($red, 5); $pen.LineJoin = 'Round'
$brush = New-Object System.Drawing.SolidBrush($red)
# almond: two arcs through corner points (cx-100,cy) and (cx+100,cy), height 90
$path = New-Object System.Drawing.Drawing2D.GraphicsPath
$path.AddBezier($cx-100,$cy, $cx-50,$cy-60, $cx+50,$cy-60, $cx+100,$cy)
$path.AddBezier($cx+100,$cy, $cx+50,$cy+60, $cx-50,$cy+60, $cx-100,$cy)
$g.DrawPath($pen, $path)
$g.FillEllipse($brush, $cx-28, $cy-28, 56, 56)
$g.CompositingMode = 'SourceCopy'
$g.FillEllipse((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::Transparent)), $cx-9, $cy-9, 18, 18)
$g.Dispose()
$bmp.Save((Join-Path $outDir 'T_BookWish_Title.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()

# ---------- 2) Please Leave the Door Open ----------
$c = New-Canvas; $bmp = $c[0]; $g = $c[1]
$bone = [System.Drawing.Color]::FromArgb(255, 222, 212, 190)
$yEnd = Draw-Block $g $bone @('PLEASE LEAVE', 'THE DOOR', 'OPEN') 78 'UNKNOWN'
$pen = New-Object System.Drawing.Pen($bone, 5); $pen.LineJoin = 'Miter'
$brush = New-Object System.Drawing.SolidBrush($bone)
$fx = ($W - 110) / 2; $fy = $yEnd + 70
$g.DrawRectangle($pen, $fx, $fy, 110, 190)
# leaf hinged on left edge, right edge inset 30px, slightly taller (top/bottom a bit beyond frame inner)
$pts = @(
  (New-Object System.Drawing.PointF($fx, $fy)),
  (New-Object System.Drawing.PointF(($fx+80), ($fy+14))),
  (New-Object System.Drawing.PointF(($fx+80), ($fy+176))),
  (New-Object System.Drawing.PointF($fx, ($fy+190)))
)
$g.DrawPolygon($pen, $pts)
# dark gap: transparent strip between leaf edge and frame right side
$g.CompositingMode = 'SourceCopy'
$tb = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::Transparent)
$g.FillRectangle($tb, ($fx+86), ($fy+8), 18, 174)
$g.Dispose()
$bmp.Save((Join-Path $outDir 'T_BookDoor_Title.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()

foreach ($n in 'T_BookWish_Title.png','T_BookDoor_Title.png') {
    $i = [System.Drawing.Image]::FromFile((Join-Path $outDir $n))
    "$n $($i.Width)x$($i.Height) $($i.PixelFormat)"; $i.Dispose()
}
