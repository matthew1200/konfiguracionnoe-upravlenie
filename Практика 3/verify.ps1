$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    py -3 -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    New-Item -ItemType Directory -Force out | Out-Null
    foreach ($name in 'reference', 'copy', 'neg', 'positive', 'mixed', 'limits') {
        .\run.bat assemble "examples/$name.json" "out/$name.bin" --test
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        switch ($name) {
            'copy' { $address = 320; $end = 322 }
            'neg' { $address = 259; $end = 260 }
            default { $address = 256; $end = 262 }
        }
        if ($name -eq 'reference') { continue }
        .\run.bat run "out/$name.bin" "out/$name.csv" $address $end
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        Get-Content "out/$name.csv"
    }
} finally {
    Pop-Location
}
