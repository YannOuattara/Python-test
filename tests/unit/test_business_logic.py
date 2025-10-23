"""Tests unitaires pour la logique métier de l'application"""
import pytest
from datetime import datetime


@pytest.mark.unit
class TestAuthentication:
    """Tests unitaires pour l'authentification"""
    
    def test_valid_email_login(self, client, mock_data_files):
        """Test connexion avec email valide"""
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        assert response.status_code == 200
        assert b'john@simplylift.co' in response.data or b'Simply Lift' in response.data
    
    def test_invalid_email_login(self, client, mock_data_files):
        """Test connexion avec email invalide"""
        response = client.post('/showSummary', data={
            'email': 'nonexistent@email.com'
        })
        assert response.status_code == 200
        assert b'Adresse incorrecte' in response.data
    
    def test_logout_functionality(self, client, mock_data_files):
        """Test déconnexion"""
        with client:
            # Connexion
            client.post('/showSummary', data={'email': 'john@simplylift.co'})
            
            # Déconnexion
            response = client.get('/logout', follow_redirects=True)
            assert response.status_code == 200
            
            # Vérifier redirection vers page d'accueil
            from flask import session
            assert 'club_email' not in session


@pytest.mark.unit
class TestPointsPageAccess:
    """Tests unitaires pour l'accès à la page des points"""
    
    def test_points_page_accessible_without_login(self, client, mock_data_files):
        """Test que la page des points est accessible sans connexion"""
        response = client.get('/points')
        assert response.status_code == 200
        # La page doit afficher les clubs et leurs points
        assert b'club' in response.data.lower() or b'points' in response.data.lower()
    
    def test_points_page_accessible_with_login(self, client, mock_data_files):
        """Test que la page des points est accessible après connexion"""
        # Connexion
        client.post('/showSummary', data={'email': 'john@simplylift.co'})
        
        # Accès à la page des points
        response = client.get('/points')
        assert response.status_code == 200


@pytest.mark.unit
class TestBookingPlacesLimit:
    """Tests unitaires pour la limite de réservation de places"""
    
    def test_booking_12_places_or_less(self, client, mock_data_files):
        """Test réservation de places inférieure ou égale à 12"""
        test_cases = [1, 5, 10, 12]
        
        for places in test_cases:
            response = client.post('/purchasePlaces', data={
                'club': 'Simply Lift',
                'competition': 'Spring Festival',
                'places': str(places)
            })
            assert response.status_code == 200
            # Devrait réussir ou au moins pas donner d'erreur de limite de 12
            if b'12' in response.data and b'limite' in response.data.lower():
                pytest.fail(f"Réservation de {places} places refusée à tort")
    
    def test_booking_more_than_12_places(self, client, mock_data_files):
        """Test réservation de places supérieure à 12"""
        test_cases = [13, 15, 20]
        
        for places in test_cases:
            response = client.post('/purchasePlaces', data={
                'club': 'Simply Lift',
                'competition': 'Spring Festival',
                'places': str(places)
            })
            assert response.status_code == 200
            assert b'12' in response.data or b'limite' in response.data.lower()
    
    def test_cumulative_booking_over_12(self, client, mock_data_files, monkeypatch):
        """Test réservation cumulée supérieure à 12"""
        import server
        
        # Mock avec une compétition où le club a déjà réservé 10 places
        test_competitions = [{
            "name": "Spring Festival",
            "date": "2026-03-27 10:00:00",
            "numberOfPlaces": "25",
            "is_past": False,
            "bookings": {
                "simply lift": 10  # Déjà 10 réservées
            }
        }]
        
        def mock_load_competitions():
            return test_competitions
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        
        # Essayer de réserver 3 places supplémentaires (total = 13 > 12)
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '3'
        })
        assert response.status_code == 200
        assert b'cumul' in response.data.lower() or b'12' in response.data


@pytest.mark.unit
class TestBookingPointsValidation:
    """Tests unitaires pour la validation des points lors de réservation"""
    
    def test_booking_with_insufficient_points(self, client, mock_data_files):
        """Test réservation quand points < places demandées"""
        # Iron Temple a 7 points
        response = client.post('/purchasePlaces', data={
            'club': 'Iron Temple',
            'competition': 'Spring Festival',
            'places': '10'  # Demande 10 places avec seulement 7 points
        })
        assert response.status_code == 200
        assert b'points' in response.data.lower()
    
    def test_booking_with_exact_points(self, client, mock_data_files):
        """Test réservation quand points = places demandées"""
        # Iron Temple a 7 points, réserver exactement 7 places
        response = client.post('/purchasePlaces', data={
            'club': 'Iron Temple',
            'competition': 'Spring Festival',
            'places': '7'
        })
        assert response.status_code == 200
        # Devrait réussir si pas d'autres contraintes


@pytest.mark.unit
class TestBookingAvailabilityValidation:
    """Tests unitaires pour la validation de disponibilité des places"""
    
    def test_booking_more_than_available_places(self, client, mock_data_files, monkeypatch):
        """Test réservation supérieure au nombre de places restantes"""
        import server
        
        # Mock avec une compétition qui a seulement 5 places
        test_competitions = [{
            "name": "Limited Competition",
            "date": "2026-06-01 10:00:00",
            "numberOfPlaces": "5",  # Seulement 5 places disponibles
            "is_past": False,
            "bookings": {}
        }]
        
        test_clubs = [{
            "name": "Simply Lift",
            "email": "john@simplylift.co",
            "points": "20"  # Assez de points
        }]
        
        def mock_load_competitions():
            return test_competitions
        
        def mock_load_clubs():
            return test_clubs
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        monkeypatch.setattr(server, 'loadClubs', mock_load_clubs)
        
        # Essayer de réserver 10 places alors qu'il n'y en a que 5
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Limited Competition',
            'places': '10'
        })
        assert response.status_code == 200
        assert b'disponible' in response.data.lower() or b'complet' in response.data.lower()


@pytest.mark.unit
class TestPastCompetitionValidation:
    """Tests unitaires pour la validation des compétitions passées"""
    
    def test_past_competition_not_bookable(self, client, mock_data_files):
        """Test qu'une compétition passée n'est pas réservable"""
        # Fall Classic est une compétition passée (2020)
        response = client.get('/book/Fall Classic/Simply Lift')
        assert response.status_code == 200
        assert b'pass' in response.data.lower()
    
    def test_purchase_on_past_competition_rejected(self, client, mock_data_files):
        """Test que l'achat sur une compétition passée est rejeté"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Fall Classic',  # Compétition passée
            'places': '3'
        })
        assert response.status_code == 200
        assert b'pass' in response.data.lower()


@pytest.mark.unit
class TestNumberFormatValidation:
    """Tests unitaires pour la validation du format des nombres"""
    
    def test_booking_with_letter_instead_of_number(self, client, mock_data_files):
        """Test réservation avec une lettre au lieu d'un nombre"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': 'a'  # Lettre au lieu de nombre
        })
        assert response.status_code == 200
        assert b'entier' in response.data.lower() or b'valide' in response.data.lower()
    
    def test_booking_with_text_instead_of_number(self, client, mock_data_files):
        """Test réservation avec du texte au lieu d'un nombre"""
        invalid_inputs = ['abc', 'trois', 'xyz', '3.5', '']
        
        for invalid_input in invalid_inputs:
            response = client.post('/purchasePlaces', data={
                'club': 'Simply Lift',
                'competition': 'Spring Festival',
                'places': invalid_input
            })
            assert response.status_code == 200
            # Devrait avoir un message d'erreur
            if invalid_input:  # Si non vide
                assert b'entier' in response.data.lower() or b'valide' in response.data.lower() or b'positif' in response.data.lower()
    
    def test_booking_with_zero(self, client, mock_data_files):
        """Test réservation de 0 places"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '0'
        })
        assert response.status_code == 200
        assert b'positif' in response.data.lower()
    
    def test_booking_with_negative_number(self, client, mock_data_files):
        """Test réservation avec un nombre négatif"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '-5'
        })
        assert response.status_code == 200
        assert b'positif' in response.data.lower()
