"""
Test de performance simple sans Locust
À utiliser en attendant de résoudre le problème de compatibilité Locust/Python 3.14
"""
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "http://localhost:5000"

def test_list_competitions_performance():
    """Test: Chargement liste < 5 secondes"""
    print("\n🔍 Test: Chargement liste compétitions")
    
    # Créer une session
    session = requests.Session()
    
    # Connexion
    session.post(f"{BASE_URL}/showSummary", data={"email": "john@simplylift.co"})
    
    # Mesurer le temps de chargement
    start = time.time()
    response = session.get(f"{BASE_URL}/welcome")
    elapsed = time.time() - start
    
    print(f"  ⏱️  Temps: {elapsed:.3f}s")
    
    if elapsed < 5.0:
        print(f"  ✅ OK: < 5s (critère Phase 2)")
    else:
        print(f"  ❌ ÉCHEC: > 5s (critère Phase 2)")
    
    return elapsed < 5.0

def test_booking_update_performance():
    """Test: Mise à jour < 2 secondes"""
    print("\n🔍 Test: Mise à jour réservation")
    
    # Créer une session
    session = requests.Session()
    
    # Connexion
    session.post(f"{BASE_URL}/showSummary", data={"email": "john@simplylift.co"})
    
    # Mesurer le temps de mise à jour
    start = time.time()
    response = session.post(f"{BASE_URL}/purchasePlaces", data={
        "club": "Simply Lift",
        "competition": "Spring Festival",
        "places": "1"
    })
    elapsed = time.time() - start
    
    print(f"  ⏱️  Temps: {elapsed:.3f}s")
    
    if elapsed < 2.0:
        print(f"  ✅ OK: < 2s (critère Phase 2)")
    else:
        print(f"  ❌ ÉCHEC: > 2s (critère Phase 2)")
    
    return elapsed < 2.0

def test_concurrent_users(num_users=6):
    """Test: 6 utilisateurs simultanés"""
    print(f"\n🔍 Test: {num_users} utilisateurs simultanés")
    
    def user_journey(user_id):
        """Simule un parcours utilisateur"""
        try:
            session = requests.Session()
            
            # Connexion
            session.post(f"{BASE_URL}/showSummary", data={"email": "john@simplylift.co"})
            
            # Consultation liste
            session.get(f"{BASE_URL}/welcome")
            
            # Consultation points
            session.get(f"{BASE_URL}/points")
            
            return f"User {user_id}: ✅ OK"
        except Exception as e:
            return f"User {user_id}: ❌ {str(e)}"
    
    # Exécuter en parallèle
    with ThreadPoolExecutor(max_workers=num_users) as executor:
        futures = [executor.submit(user_journey, i+1) for i in range(num_users)]
        
        results = []
        for future in as_completed(futures):
            result = future.result()
            print(f"  {result}")
            results.append(result)
    
    success_count = sum(1 for r in results if "✅" in r)
    print(f"\n  📊 Résultat: {success_count}/{num_users} utilisateurs OK")
    
    return success_count == num_users

if __name__ == "__main__":
    print("=" * 60)
    print("Tests de Performance - Phase 2")
    print("=" * 60)
    print("\n⚠️  Assurez-vous que le serveur Flask tourne sur http://localhost:5000")
    print("    (python server.py dans un autre terminal)\n")
    
    input("Appuyez sur Entrée pour commencer les tests...")
    
    results = []
    
    # Test 1: Chargement liste
    try:
        result1 = test_list_competitions_performance()
        results.append(("Chargement liste < 5s", result1))
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        results.append(("Chargement liste < 5s", False))
    
    # Test 2: Mise à jour
    try:
        result2 = test_booking_update_performance()
        results.append(("Mise à jour < 2s", result2))
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        results.append(("Mise à jour < 2s", False))
    
    # Test 3: Utilisateurs simultanés
    try:
        result3 = test_concurrent_users(6)
        results.append(("6 utilisateurs simultanés", result3))
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        results.append(("6 utilisateurs simultanés", False))
    
    # Résumé
    print("\n" + "=" * 60)
    print("Résumé des Tests Phase 2")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\n📊 Total: {passed}/{total} tests passés")
    
    if passed == total:
        print("\n🎉 Tous les critères Phase 2 sont respectés!")
    else:
        print(f"\n⚠️  {total - passed} test(s) ont échoué")
    
    print("\n💡 Pour des tests plus détaillés, utilisez Locust une fois")
    print("   le problème de compatibilité Python 3.14 résolu.")
