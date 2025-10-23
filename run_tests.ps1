# Script de validation complète des tests
# Usage: .\run_tests.ps1

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "   Validation Tests - GUDLFT System" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier que l'environnement virtuel est activé
if (-not $env:VIRTUAL_ENV) {
    Write-Host "⚠️  Activation de l'environnement virtuel..." -ForegroundColor Yellow
    .\venv\Scripts\Activate.ps1
}

Write-Host "✓ Environnement virtuel activé" -ForegroundColor Green
Write-Host ""

# Étape 1: Tests unitaires
Write-Host "📋 Étape 1/4: Tests unitaires..." -ForegroundColor Cyan
pytest -m unit -v
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Tests unitaires échoués" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Tests unitaires: OK" -ForegroundColor Green
Write-Host ""

# Étape 2: Tests d'intégration
Write-Host "📋 Étape 2/4: Tests d'intégration..." -ForegroundColor Cyan
pytest -m integration -v
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Tests d'intégration échoués" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Tests d'intégration: OK" -ForegroundColor Green
Write-Host ""

# Étape 3: Tests fonctionnels
Write-Host "📋 Étape 3/4: Tests fonctionnels..." -ForegroundColor Cyan
pytest -m functional -v
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Tests fonctionnels échoués" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Tests fonctionnels: OK" -ForegroundColor Green
Write-Host ""

# Étape 4: Couverture de code
Write-Host "📋 Étape 4/4: Analyse de couverture..." -ForegroundColor Cyan
pytest --cov=server --cov-report=html --cov-report=term-missing --cov-fail-under=60
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Couverture insuffisante (< 60%)" -ForegroundColor Red
    Write-Host "Consultez htmlcov/index.html pour les détails" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Couverture ≥ 60%: OK" -ForegroundColor Green
Write-Host ""

# Résumé
Write-Host "=====================================" -ForegroundColor Green
Write-Host "   ✅ TOUS LES TESTS PASSENT!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Résumé:" -ForegroundColor Cyan
Write-Host "  ✓ Tests unitaires" -ForegroundColor Green
Write-Host "  ✓ Tests d'intégration" -ForegroundColor Green
Write-Host "  ✓ Tests fonctionnels" -ForegroundColor Green
Write-Host "  ✓ Couverture ≥ 60%" -ForegroundColor Green
Write-Host ""
Write-Host "Rapport HTML: htmlcov/index.html" -ForegroundColor Yellow
Write-Host ""
Write-Host "✅ Prêt pour commit/push!" -ForegroundColor Green
