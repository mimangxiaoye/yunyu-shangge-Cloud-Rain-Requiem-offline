$ErrorActionPreference = 'Continue'
$doc = 'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇\必看安装说明.doc'
foreach($prog in @('Word.Application','KWps.Application','WPS.Application')){
    try {
        $app = New-Object -ComObject $prog
        $app.Visible = $false
        $d = $app.Documents.Open($doc, $false, $true)
        Write-Host "=== $prog ==="
        $d.Content.Text
        $d.Close($false)
        $app.Quit()
        break
    } catch {
        Write-Host "FAIL $prog : $($_.Exception.Message)"
    }
}
