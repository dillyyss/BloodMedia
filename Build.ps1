$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (!$env:MARROW_SDK) { throw 'Set MARROW_SDK to the extracted Marrow SDK.' }
    New-Item -ItemType Directory -Force build | Out-Null
    marrow test ./bloodmedia --all-errors
    if ($LASTEXITCODE) { throw 'Blood tests failed' }
    marrow check ./bloodmedia --strict-wiring
    if ($LASTEXITCODE) { throw 'Wiring validation failed' }
    marrow fuse --compile ./bloodmedia --sdk $env:MARROW_SDK --mc 26.4.1 --release -o build/BloodMedia.clot
    if ($LASTEXITCODE) { throw 'Compilation failed' }
    marrow inspect build/BloodMedia.clot --content
    if ($LASTEXITCODE) { throw 'Package verification failed' }
} finally { Pop-Location }
