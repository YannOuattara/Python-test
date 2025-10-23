"""Tests de performance avec Locust pour l'application de réservation"""
from locust import HttpUser, task, between
import random


class SecretaryUser(HttpUser):
    """Simule un secrétaire de club utilisant l'application"""
    
    # Temps d'attente entre les actions (1 à 3 secondes)
    wait_time = between(1, 3)
    
    # Données de test
    clubs = [
        {"name": "Simply Lift", "email": "john@simplylift.co"},
        {"name": "Iron Temple", "email": "admin@irontemple.com"},
        {"name": "She Lifts", "email": "kate@shelifts.co.uk"}
    ]
    
    competitions = [
        "Spring Festival",
        "Global Open 2025",
        "Winter Nationals 2025"
    ]
    
    def on_start(self):
        """Exécuté au démarrage de chaque utilisateur simulé"""
        # Sélectionner un club aléatoire pour cet utilisateur
        self.club = random.choice(self.clubs)
        # Connexion
        self.login()
    
    def login(self):
        """Connexion avec un email de club"""
        with self.client.post(
            "/showSummary",
            data={"email": self.club["email"]},
            catch_response=True,
            name="Login"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Login failed with status {response.status_code}")
    
    @task(5)
    def view_competitions(self):
        """
        Tâche: Consulter la liste des compétitions
        Poids 5 = exécutée 5x plus souvent que weight=1
        Critère Phase 2: < 5 secondes
        """
        with self.client.get(
            "/welcome",
            catch_response=True,
            name="View Competitions List"
        ) as response:
            if response.status_code == 200:
                # Vérifier le temps de réponse (Phase 2: < 5s)
                if response.elapsed.total_seconds() < 5.0:
                    response.success()
                else:
                    response.failure(
                        f"Trop lent: {response.elapsed.total_seconds():.2f}s (max 5s)"
                    )
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(3)
    def view_booking_page(self):
        """
        Tâche: Consulter la page de réservation
        Poids 3
        """
        competition = random.choice(self.competitions)
        with self.client.get(
            f"/book/{competition}/{self.club['name']}",
            catch_response=True,
            name="View Booking Page"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(2)
    def make_booking(self):
        """
        Tâche: Effectuer une réservation
        Poids 2
        Critère Phase 2: < 2 secondes pour mise à jour
        """
        competition = random.choice(self.competitions)
        places = random.randint(1, 5)  # Réserver entre 1 et 5 places
        
        with self.client.post(
            "/purchasePlaces",
            data={
                "club": self.club["name"],
                "competition": competition,
                "places": str(places)
            },
            catch_response=True,
            name="Make Booking"
        ) as response:
            if response.status_code == 200:
                # Vérifier le temps de réponse (Phase 2: < 2s pour mise à jour)
                if response.elapsed.total_seconds() < 2.0:
                    response.success()
                else:
                    response.failure(
                        f"Mise à jour trop lente: {response.elapsed.total_seconds():.2f}s (max 2s)"
                    )
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(4)
    def view_points(self):
        """
        Tâche: Consulter le tableau public des points
        Poids 4
        """
        with self.client.get(
            "/points",
            catch_response=True,
            name="View Points Table"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def logout(self):
        """
        Tâche: Déconnexion
        Poids 1 (moins fréquent)
        """
        with self.client.get(
            "/logout",
            catch_response=True,
            name="Logout"
        ) as response:
            # Logout redirige, donc 302 est acceptable
            if response.status_code in [200, 302]:
                response.success()
                # Se reconnecter pour continuer les tests
                self.login()
            else:
                response.failure(f"Status code: {response.status_code}")


class PublicUser(HttpUser):
    """Simule un utilisateur public consultant uniquement les points"""
    
    wait_time = between(2, 5)
    
    @task
    def view_public_points(self):
        """Consultation publique du tableau des points"""
        with self.client.get(
            "/points",
            catch_response=True,
            name="Public Points View"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")


# Configuration pour les tests
# Lancer avec: locust -f tests/performance/locustfile.py --host=http://localhost:5000
# Interface web: http://localhost:8089
# 
# Configuration recommandée Phase 2:
# - Nombre d'utilisateurs: 6 (minimum requis)
# - Spawn rate: 1 utilisateur/seconde
# - Durée: 2 minutes minimum
#
# Critères de succès:
# - Liste compétitions: < 5s (95e percentile)
# - Mise à jour points: < 2s (95e percentile)
# - Taux d'erreur: < 1%
# - RPS (requests per second): stable
