<#
.SYNOPSIS
  Runs final/generator/dist/submission.zip inside the official Jupyter SciPy Docker environment
  (quay.io/jupyter/scipy-notebook + AnyAscii, Faker, Geopandas, Polars, Pycountry)
  and reports runtime, peak memory, and basic output.csv verification.
#>

param(
    [string]$ZipPath = "$PSScriptRoot\..\dist\submission.zip",
    [string]$ImageTag = "umdac-swift-eval:latest",
    [switch]$RebuildImage
)

$ErrorActionPreference = "Stop"

# 1. Verify Docker daemon is reachable
docker info --format '{{.ServerVersion}}' | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Docker daemon is not running. Start Docker Desktop first, then re-run this script."
    exit 1
}

if (-not (Test-Path $ZipPath)) {
    Write-Error "Submission ZIP not found at $ZipPath. Run check_submission.py first."
    exit 1
}

# 2. Build/cache official evaluation image layer once
$imgExists = docker images -q $ImageTag
if ($RebuildImage -or [string]::IsNullOrWhiteSpace($imgExists)) {
    Write-Host "Building local Docker image $ImageTag from quay.io/jupyter/scipy-notebook..."
    $tmpDockerDir = Join-Path ([System.IO.Path]::GetTempPath()) ("umdac_docker_" + [System.Guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Path $tmpDockerDir | Out-Null
    try {
        @"
FROM quay.io/jupyter/scipy-notebook
RUN pip install --no-cache-dir anyascii faker geopandas polars pycountry
WORKDIR /work
"@ | Set-Content -Path (Join-Path $tmpDockerDir "Dockerfile") -Encoding UTF8

        docker build -t $ImageTag $tmpDockerDir
        if ($LASTEXITCODE -ne 0) { throw "Docker build failed." }
    }
    finally {
        Remove-Item -Recurse -Force $tmpDockerDir -ErrorAction SilentlyContinue
    }
}

# 3. Extract submission ZIP to a fresh temp folder (exact grader simulation, no repo access)
$workDir = Join-Path ([System.IO.Path]::GetTempPath()) ("umdac_run_" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $workDir | Out-Null

try {
    Expand-Archive -Path $ZipPath -DestinationPath $workDir -Force
    $uncompBytes = (Get-ChildItem -Path $workDir -Recurse -File | Measure-Object -Property Length -Sum).Sum
    Write-Host ("Extracted submission: {0:N0} bytes ({1:N3} MiB)" -f $uncompBytes, ($uncompBytes / 1MB))

    # 4. Run main.__main__() with network disabled (--network none) to enforce no-internet rule
    Write-Host "Running main.__main__() inside $ImageTag (--network none)..."
    $pyCmd = @"
import os, resource, time, main
t0 = time.perf_counter()
main.__main__()
dt = time.perf_counter() - t0
peak_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
out = os.path.join(os.getcwd(), 'output.csv')
assert os.path.exists(out), 'output.csv not found!'
sz_mb = os.path.getsize(out) / (1024 * 1024)
print(f'[DOCKER] runtime={dt:.2f}s peak_rss={peak_mb:.1f}MB output_size={sz_mb:.1f}MB')
"@

    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    docker run --rm --network none -v "${workDir}:/work" -w /work $ImageTag python -c $pyCmd
    $sw.Stop()
    if ($LASTEXITCODE -ne 0) { throw "Docker execution failed with exit code $LASTEXITCODE" }
    Write-Host ("Docker wall-clock time (including container start): {0:N2}s" -f $sw.Elapsed.TotalSeconds)
}
finally {
    Remove-Item -Recurse -Force $workDir -ErrorAction SilentlyContinue
}
