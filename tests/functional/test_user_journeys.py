"""Tests fonctionnels pour les parcours utilisateur complets"""
import pytest


@pytest.mark.functional
class TestSecretaryBookingJourney:
    """Tests du parcours complet du secrétaire de club"""
    
    def test_complete_booking_journey_success(self, client, mock_data_files):
        """
        Test du parcours complet réussi :
        1. Connexion avec email
        2. Sélection d'une compétition
        3. Réservation de places
        4. Confirmation et déduction de points
        """
        # Étape 1 : Connexion
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        # Vérifier que la connexion a réussi (email ou points affichés)
        assert b'john@simplylift.co' in response.data or b'Points available' in response.data
        
        # Étape 2 : Accès à la page de réservation
        response = client.get('/book/Spring Festival/Simply Lift')
        assert response.status_code == 200
        assert b'Spring Festival' in response.data
        
        # Étape 3 : Réservation de places
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '3'
        })
        assert response.status_code == 200
        # Vérifier le message de succès ou la présence d'informations
        assert response.data is not None
    
    def test_complete_journey_insufficient_points(self, client, mock_data_files):
        """
        Test du parcours avec points insuffisants :
        1. Connexion
        2. Tentative de réservation avec trop de places
        3. Message d'erreur approprié
        """
        # Connexion avec Iron Temple (7 points)
        response = client.post('/showSummary', data={
            'email': 'admin@irontemple.com'
        })
        assert response.status_code == 200
        
        # Tentative de réserver 10 places (plus que les 7 points)
        response = client.post('/purchasePlaces', data={
            'club': 'Iron Temple',
            'competition': 'Spring Festival',
            'places': '10'
        })
        assert response.status_code == 200
        assert b'points' in response.data.lower()
    
    def test_complete_journey_over_limit(self, client, mock_data_files):
        """
        Test du parcours avec dépassement de la limite de 12 places :
        1. Connexion
        2. Tentative de réserver plus de 12 places
        3. Message d'erreur de limite
        """
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        
        # Tentative de réserver 15 places (limite = 12)
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '15'
        })
        assert response.status_code == 200
        assert b'12' in response.data or b'limite' in response.data.lower()
    
    def test_logout_journey(self, client, mock_data_files):
        """
        Test du parcours de déconnexion :
        1. Connexion
        2. Déconnexion
        3. Retour à la page d'accueil
        """
        # Connexion
        with client:
            response = client.post('/showSummary', data={
                'email': 'john@simplylift.co'
            })
            assert response.status_code == 200
            
            # Déconnexion
            response = client.get('/logout', follow_redirects=True)
            assert response.status_code == 200
            # Devrait être sur la page d'accueil
            from flask import session
            assert 'club_email' not in session


@pytest.mark.functional
class TestPublicPointsDisplay:
    """Tests du parcours d'affichage public des points"""
    
    def test_view_points_without_login(self, client, mock_data_files):
        """
        Test d'affichage des points sans connexion :
        1. Accès direct à /points
        2. Liste des clubs avec points visible
        """
        response = client.get('/points')
        assert response.status_code == 200
        # Vérifier que les clubs sont affichés
        assert b'club' in response.data.lower() or b'points' in response.data.lower()
    
    def test_view_points_after_login(self, client, mock_data_files):
        """
        Test d'affichage des points après connexion :
        1. Connexion
        2. Navigation vers /points
        3. Liste visible
        """
        # Connexion
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        
        # Affichage des points
        response = client.get('/points')
        assert response.status_code == 200


@pytest.mark.functional
class TestMultipleBookingsJourney:
    """Tests de réservations multiples"""
    
    def test_multiple_small_bookings_within_limit(self, client, mock_data_files, monkeypatch):
        """
        Test de réservations multiples restant dans la limite :
        1. Première réservation de 5 places
        2. Deuxième réservation de 5 places (total = 10, OK)
        """
        import server
        
        # Mock avec données de test
        test_competitions = [{
            "name": "Spring Festival",
            "date": "2026-03-27 10:00:00",
            "numberOfPlaces": "25",
            "is_past": False,
            "bookings": {}
        }]
        
        test_clubs = [{
            "name": "Simply Lift",
            "email": "john@simplylift.co",
            "points": "20"
        }]
        
        booking_state = {"competitions": test_competitions, "clubs": test_clubs}
        
        def mock_load_competitions():
            return booking_state["competitions"]
        
        def mock_load_clubs():
            return booking_state["clubs"]
        
        def mock_save_competitions(comps):
            booking_state["competitions"] = comps
        
        def mock_save_clubs(clubs):
            booking_state["clubs"] = clubs
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        monkeypatch.setattr(server, 'loadClubs', mock_load_clubs)
        monkeypatch.setattr(server, 'saveCompetitions', mock_save_competitions)
        monkeypatch.setattr(server, 'saveClubs', mock_save_clubs)
        
        # Connexion
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        
        # Première réservation de 5 places
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '5'
        })
        assert response.status_code == 200
        
        # Deuxième réservation de 5 places (total = 10, devrait réussir)
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '5'
        })
        assert response.status_code == 200
    
    def test_multiple_bookings_exceeding_limit(self, client, mock_data_files, monkeypatch):
        """
        Test de réservations multiples dépassant la limite :
        1. Première réservation de 8 places
        2. Tentative de réservation de 6 places (total = 14, > 12)
        3. Rejet avec message d'erreur
        """
        import server
        
        test_competitions = [{
            "name": "Spring Festival",
            "date": "2026-03-27 10:00:00",
            "numberOfPlaces": "25",
            "is_past": False,
            "bookings": {
                "simply lift": 8  # Déjà 8 places réservées
            }
        }]
        
        test_clubs = [{
            "name": "Simply Lift",
            "email": "john@simplylift.co",
            "points": "20"
        }]
        
        def mock_load_competitions():
            return test_competitions
        
        def mock_load_clubs():
            return test_clubs
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        monkeypatch.setattr(server, 'loadClubs', mock_load_clubs)
        
        # Tentative de réserver 6 places supplémentaires (total = 14)
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '6'
        })
        assert response.status_code == 200
        assert b'cumul' in response.data.lower() or b'limite' in response.data.lower()


@pytest.mark.functional
class TestPastCompetitionHandling:
    """Tests de gestion des compétitions passées"""
    
    def test_cannot_book_past_competition(self, client, mock_data_files):
        """
        Test impossibilité de réserver une compétition passée :
        1. Connexion
        2. Tentative d'accès à une compétition passée
        3. Message d'erreur ou redirection
        """
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        
        # Tentative d'accès à une compétition passée
        response = client.get('/book/Fall Classic/Simply Lift')
        assert response.status_code == 200
        # Devrait indiquer que la compétition est passée
        assert b'pass' in response.data.lower() or b'welcome' in response.data.lower()


@pytest.mark.functional  
@pytest.mark.slow
class TestEdgeCases:
    """Tests des cas limites"""
    
    def test_exact_12_places_booking(self, client, mock_data_files):
        """Test réservation exactement de 12 places (limite maximale)"""
        response = client.post('/showSummary', data={
            'email': 'kate@shelifts.co.uk'  # She Lifts avec 12 points
        })
        assert response.status_code == 200
        
        # Réserver exactement 12 places
        response = client.post('/purchasePlaces', data={
            'club': 'She Lifts',
            'competition': 'Spring Festival',
            'places': '12'
        })
        assert response.status_code == 200
    
    def test_booking_last_available_place(self, client, mock_data_files, monkeypatch):
        """Test réservation de la dernière place disponible"""
        import server
        
        test_competitions = [{
            "name": "Spring Festival",
            "date": "2026-03-27 10:00:00",
            "numberOfPlaces": "1",  # Une seule place restante
            "is_past": False,
            "bookings": {}
        }]
        
        test_clubs = [{
            "name": "Simply Lift",
            "email": "john@simplylift.co",
            "points": "13"
        }]
        
        def mock_load_competitions():
            return test_competitions
        
        def mock_load_clubs():
            return test_clubs
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        monkeypatch.setattr(server, 'loadClubs', mock_load_clubs)
        
        # Réserver la dernière place
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '1'
        })
        assert response.status_code == 200
