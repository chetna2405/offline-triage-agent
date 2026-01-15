# verify_fixed.ps1 - CORRECTED VERSION
Write-Host "🔍 VERIFYING DOWNLOADS (Windows)" -ForegroundColor Cyan
Write-Host "=========================================="

# Check directory structure
Write-Host "`n📁 CHECKING DIRECTORY STRUCTURE:" -ForegroundColor Yellow
$modelsDir = ".\models"

if (Test-Path $modelsDir) {
    Write-Host "✅ Models directory exists" -ForegroundColor Green
    
    # Check subdirectories
    $subDirs = @("whisper", "slm", "embeddings")
    foreach ($dir in $subDirs) {
        $fullPath = "$modelsDir\$dir"
        if (Test-Path $fullPath) {
            $fileCount = (Get-ChildItem $fullPath -File | Measure-Object).Count
            Write-Host "  ✅ $dir : $fileCount files" -ForegroundColor Green
        } else {
            Write-Host "  ❌ $dir : Missing" -ForegroundColor Red
        }
    }
} else {
    Write-Host "❌ Models directory not found" -ForegroundColor Red
}

# Check model files
Write-Host "`n📦 CHECKING MODEL FILES:" -ForegroundColor Yellow

$requiredFiles = @{
    "whisper" = @("config.json", "pytorch_model.bin", "tokenizer.json")
    "slm" = @("config.json", "pytorch_model.bin")
    "embeddings" = @("config.json", "pytorch_model.bin")
}

foreach ($model in $requiredFiles.Keys) {
    $modelPath = "$modelsDir\$model"
    Write-Host "`n$($model.ToUpper()):" -ForegroundColor White
    
    if (Test-Path $modelPath) {
        foreach ($file in $requiredFiles[$model]) {
            $filePath = "$modelPath\$file"
            if (Test-Path $filePath) {
                $size = (Get-Item $filePath).Length / 1MB
                Write-Host "  ✅ $file : $([math]::Round($size, 2)) MB" -ForegroundColor Green
            } else {
                Write-Host "  ❌ $file : Missing" -ForegroundColor Red
            }
        }
    } else {
        Write-Host "  ❌ Directory not found" -ForegroundColor Red
    }
}

# Calculate total size
Write-Host "`n💾 STORAGE USAGE:" -ForegroundColor Yellow
$totalSize = 0

if (Test-Path $modelsDir) {
    $models = Get-ChildItem $modelsDir -Directory
    foreach ($model in $models) {
        $size = (Get-ChildItem $model.FullName -Recurse -File | Measure-Object -Property Length -Sum).Sum / 1GB
        $totalSize += $size
        Write-Host "  $($model.Name): $([math]::Round($size, 2)) GB" -ForegroundColor White
    }
    
    Write-Host "  Total: $([math]::Round($totalSize, 2)) GB" -ForegroundColor Cyan
}

# Check model_index.json
Write-Host "`n📋 CHECKING MODEL INDEX:" -ForegroundColor Yellow
$indexPath = "$modelsDir\model_index.json"
if (Test-Path $indexPath) {
    try {
        $index = Get-Content $indexPath | ConvertFrom-Json
        $modelCount = ($index.models | Get-Member -MemberType NoteProperty).Count
        Write-Host "✅ Model index found with $modelCount models" -ForegroundColor Green
        
        foreach ($prop in $index.models.PSObject.Properties) {
            Write-Host "  • $($prop.Name): $($prop.Value.model_name)" -ForegroundColor White
        }
    } catch {
        Write-Host "⚠️  Could not read model_index.json" -ForegroundColor Yellow
    }
} else {
    Write-Host "❌ model_index.json not found" -ForegroundColor Red
}

# Check Python packages - FIXED THIS LINE
Write-Host "`n🐍 CHECKING PYTHON PACKAGES:" -ForegroundColor Yellow
try {
    python -c "import torch, transformers, sentence_transformers; print('All Python packages installed')"
} catch {
    Write-Host "❌ Python packages missing or error" -ForegroundColor Red
}

# Summary
Write-Host "`n=========================================="
Write-Host "📊 VERIFICATION SUMMARY:" -ForegroundColor Cyan

if ($totalSize -gt 1) {
    Write-Host "🎉 SUCCESS! Models downloaded ($([math]::Round($totalSize, 2)) GB)" -ForegroundColor Green
    Write-Host "`nNext steps:"
    Write-Host "1. Run: docker-compose up --build"
    Write-Host "2. Open: http://localhost:8501"
} else {
    Write-Host "⚠️  ISSUES: Models may not be fully downloaded" -ForegroundColor Yellow
    Write-Host "`nTry: python download_models.py --lightweight"
}