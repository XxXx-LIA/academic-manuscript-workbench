param([string]$Pptx)
$ErrorActionPreference = 'Stop'
$app = New-Object -ComObject PowerPoint.Application
$pres = $null
$base = [IO.Path]::Combine([IO.Path]::GetDirectoryName($Pptx),[IO.Path]::GetFileNameWithoutExtension($Pptx))
function Measure-Box($item, $key, $x=$item.Left, $y=$item.Top, $w=$item.Width, $h=$item.Height) {
  if (-not $item.HasTextFrame -or -not $item.TextFrame.HasText) {return}
  $r=$item.TextFrame.TextRange
  $l=$r.BoundLeft - $x
  $t=$r.BoundTop - $y
  $b=$h - $t - $r.BoundHeight
  $right=$w - $l - $r.BoundWidth
  if ([Math]::Min([Math]::Min($l,$t),[Math]::Min($right,$b)) -lt -0.3) {
    throw ("Overflow {0} {1}: {2:n1},{3:n1},{4:n1},{5:n1}" -f $key,$item.Name,$l,$t,$right,$b)
  }
}

try {
 $pres = $app.Presentations.Open($Pptx,-1,0,0)
 foreach($s in $pres.Slides) {
  foreach($item in $s.Shapes) {
   if ($item.HasTable) {
    $tbl=$item.Table
    Write-Output ("slide "+$s.SlideIndex+" table height "+$item.Height)
    $y0=$item.Top
    for ($i=1;$i -le $tbl.Rows.Count;$i++) {
     $x0=$item.Left
     for ($j=1;$j -le $tbl.Columns.Count;$j++) {
       Measure-Box $tbl.Cell($i,$j).Shape "$($s.SlideIndex)/$i/$j" $x0 $y0 $tbl.Columns.Item($j).Width $tbl.Rows.Item($i).Height
       $x0 += $tbl.Columns.Item($j).Width
     }
     $y0 += $tbl.Rows.Item($i).Height
    }
   } else {
   Measure-Box $item $s.SlideIndex
   }
  }
  $s.Export(($base + "-" + $s.SlideIndex + ".png"),"PNG",1280,[int](1280*$pres.PageSetup.SlideHeight/$pres.PageSetup.SlideWidth))
 }
} finally {
 if ($pres) {
  $pres.Close()
  [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres)
 }
 [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
