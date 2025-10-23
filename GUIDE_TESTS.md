# Guide d'Exécution des Tests

## Installation des Dépendances

Assurez-vous d'avoir installé toutes les dépendances :

```bash
pip install -r requirements.txt
```

Dépendances de test principales :
- `pytest` - Framework de test
- `pytest-cov` - Couverture de code
- `flask` - Framework web

---

## Structure des Tests

```
tests/
├── conftest.py                          # Configuration et fixtures communes
├── unit/                                # Tests unitaires
│   ├── test_business_logic.py          # Logique métier
│   ├── test_data_operations.py         # Opérations de données
│   └── test_helpers.py                 # Fonctions utilitaires
├── integration/                         # Tests d'intégration
│   ├── test_routes_authentication.py   # Routes d'authentification
│   └── test_routes_booking.py          # Routes de réservation
├── functional/                          # Tests fonctionnels
│   └── test_user_journeys.py           # Parcours utilisateur complets
└── performance/                         # Tests de performance
    └── simple_perf_test.py             # Tests de performance basiques
```

---

## Commandes de Test

### 1. Exécuter TOUS les tests

```bash
pytest
```

ou avec plus de détails :

```bash
pytest -v
```

### 2. Exécuter par type de test

#### Tests unitaires uniquement
```bash
pytest -m unit
```

#### Tests d'intégration uniquement
```bash
pytest -m integration
```

#### Tests fonctionnels uniquement
```bash
pytest -m functional
```

### 3. Exécuter un fichier spécifique

```bash
# Tests de logique métier
pytest tests/unit/test_business_logic.py

# Tests d'authentification
pytest tests/integration/test_routes_authentication.py

# Tests de réservation
pytest tests/integration/test_routes_booking.py

# Tests de parcours utilisateur
pytest tests/functional/test_user_journeys.py
```

### 4. Exécuter une classe spécifique

```bash
# Classe d'authentification
pytest tests/unit/test_business_logic.py::TestAuthentication

# Classe de limite de places
pytest tests/unit/test_business_logic.py::TestBookingPlacesLimit
```

### 5. Exécuter un test spécifique

```bash
# Test de connexion valide
pytest tests/unit/test_business_logic.py::TestAuthentication::test_valid_email_login

# Test de format de nombre
pytest tests/unit/test_business_logic.py::TestNumberFormatValidation::test_booking_with_letter_instead_of_number
```

---

## Rapport de Couverture

### Générer un rapport de couverture HTML

```bash
pytest --cov=server --cov-report=html
```

Le rapport sera généré dans le dossier `htmlcov/`. Ouvrez `htmlcov/index.html` dans un navigateur.

### Afficher la couverture dans le terminal

```bash
pytest --cov=server --cov-report=term
```

### Rapport détaillé avec lignes manquantes

```bash
pytest --cov=server --cov-report=term-missing
```

---

## Options Utiles

### Mode verbeux (détails complets)

```bash
pytest -v
```

### Afficher les prints pendant les tests

```bash
pytest -s
```

### Arrêter au premier échec

```bash
pytest -x
```

### Exécuter les tests en parallèle (plus rapide)

```bash
pip install pytest-xdist
pytest -n auto
```

### Afficher les tests les plus lents

```bash
pytest --durations=10
```

### Mode watch (relancer les tests automatiquement)

```bash
pip install pytest-watch
ptw
```

---

## Vérifications Avant de Committer

Exécutez cette suite complète :

```bash
# 1. Tous les tests
pytest -v

# 2. Vérifier la couverture
pytest --cov=server --cov-report=term-missing

# 3. Tests par catégorie
pytest -m unit -v
pytest -m integration -v
pytest -m functional -v
```

---

## Déboguer un Test qui Échoue

### 1. Mode verbeux pour plus d'informations

```bash
pytest -v tests/path/to/test.py::TestClass::test_method
```

### 2. Afficher les prints et variables

```bash
pytest -s tests/path/to/test.py::TestClass::test_method
```

### 3. Entrer en mode debug interactif (pdb)

Ajoutez `import pdb; pdb.set_trace()` dans votre test, puis :

```bash
pytest -s tests/path/to/test.py::TestClass::test_method
```

### 4. Voir les traceback complets

```bash
pytest --tb=long tests/path/to/test.py
```

---

## Résultats Attendus

### Tous les tests doivent passer ✅

```
======================== test session starts ========================
collected 82 items

tests/unit/test_business_logic.py ...................... [ 26%]
tests/unit/test_data_operations.py ...........        [ 40%]
tests/integration/test_routes_authentication.py .... [ 55%]
tests/integration/test_routes_booking.py ........... [ 75%]
tests/functional/test_user_journeys.py ............. [100%]

======================== 82 passed in 5.23s =========================
```

### Couverture attendue

- **Objectif minimum** : 80% de couverture
- **Objectif recommandé** : 90%+ de couverture
- **Fichiers critiques** : server.py doit avoir >90% de couverture

---

## Tests par Fonctionnalité

### Tester l'authentification uniquement

```bash
pytest tests/unit/test_business_logic.py::TestAuthentication -v
pytest tests/integration/test_routes_authentication.py -v
```

### Tester les réservations uniquement

```bash
pytest tests/unit/test_business_logic.py::TestBookingPlacesLimit -v
pytest tests/integration/test_routes_booking.py -v
pytest tests/functional/test_user_journeys.py::TestSecretaryBookingJourney -v
```

### Tester la validation des données

```bash
pytest tests/unit/test_business_logic.py::TestNumberFormatValidation -v
pytest tests/unit/test_business_logic.py::TestBookingPointsValidation -v
pytest tests/unit/test_business_logic.py::TestBookingAvailabilityValidation -v
```

---

## Intégration Continue (CI/CD)

### Configuration GitHub Actions (exemple)

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=server --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

---

## Bonnes Pratiques

1. ✅ **Toujours exécuter les tests avant de committer**
   ```bash
   pytest -v
   ```

2. ✅ **Vérifier la couverture régulièrement**
   ```bash
   pytest --cov=server --cov-report=term-missing
   ```

3. ✅ **Tester les nouvelles fonctionnalités**
   - Écrire les tests AVANT le code (TDD)
   - Au minimum, écrire les tests en même temps

4. ✅ **Garder les tests rapides**
   - Tests unitaires : < 0.1s chacun
   - Tests d'intégration : < 1s chacun
   - Tests fonctionnels : < 5s chacun

5. ✅ **Isoler les tests**
   - Chaque test doit être indépendant
   - Utiliser des fixtures pour les données
   - Ne pas dépendre de l'ordre d'exécution

---

## Dépannage

### Problème : ImportError

```bash
# Solution : Installer les dépendances
pip install -r requirements.txt
```

### Problème : Tests échouent de manière aléatoire

```bash
# Solution : Vérifier l'isolation des tests
# Les fixtures mock_data_files doivent être utilisées
pytest -v tests/path/to/failing_test.py
```

### Problème : Couverture trop faible

```bash
# Identifier les lignes non couvertes
pytest --cov=server --cov-report=html
# Ouvrir htmlcov/index.html
```

### Problème : Tests trop lents

```bash
# Identifier les tests lents
pytest --durations=10

# Exécuter en parallèle
pip install pytest-xdist
pytest -n auto
```

---

## Contact et Support

Pour toute question sur les tests :
1. Consulter la documentation : `TEST_COVERAGE_SUMMARY.md`
2. Vérifier les fixtures dans : `tests/conftest.py`
3. Examiner les exemples dans les fichiers de test existants

---

**Dernière mise à jour** : Octobre 2025
