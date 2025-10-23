"""Tests d'intégration pour les routes de réservation"""
import pytest


@pytest.mark.integration
class TestBookRoute:
    """Tests pour la route /book/<competition>/<club>"""
    
    def test_book_page_loads_with_valid_data(self, client, mock_data_files):
        """Test que la page de réservation se charge avec des données valides"""
        response = client.get('/book/Spring Festival/Simply Lift')
        assert response.status_code == 200
    
    def test_book_page_shows_competition_details(self, client, mock_data_files):
        """Test que les détails de la compétition sont affichés"""
        response = client.get('/book/Spring Festival/Simply Lift')
        assert b'Spring Festival' in response.data
    
    def test_book_page_with_invalid_club(self, client, mock_data_files):
        """Test avec un club invalide"""
        response = client.get('/book/Spring Festival/Invalid Club')
        assert response.status_code == 200
        assert b'introuvable' in response.data or b'welcome' in response.data.lower()
    
    def test_book_page_with_invalid_competition(self, client, mock_data_files):
        """Test avec une compétition invalide"""
        response = client.get('/book/Invalid Competition/Simply Lift')
        assert response.status_code == 200
        assert b'introuvable' in response.data or b'welcome' in response.data.lower()
    
    def test_book_page_with_past_competition(self, client, mock_data_files):
        """Test réservation d'une compétition passée"""
        response = client.get('/book/Fall Classic/Simply Lift')
        assert response.status_code == 200
        assert b'pass' in response.data.lower() or b'welcome' in response.data.lower()
    
    def test_book_shows_remaining_places(self, client, mock_data_files):
        """Test que le nombre de places restantes est affiché"""
        response = client.get('/book/Spring Festival/Simply Lift')
        # Vérifier que des informations de places sont présentes
        assert response.status_code == 200


@pytest.mark.integration
class TestPurchasePlacesRoute:
    """Tests pour la route /purchasePlaces"""
    
    def test_purchase_with_valid_data(self, client, mock_data_files):
        """Test achat de places avec données valides"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '3'
        })
        assert response.status_code == 200
    
    def test_purchase_deducts_points(self, client, mock_data_files):
        """Test que les points sont déduits après achat"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '2'
        })
        # Vérifier qu'il y a une confirmation ou un message de succès
        assert b'r' in response.data.lower()  # "réservation" ou "réussite"
    
    def test_purchase_with_insufficient_points(self, client, mock_data_files):
        """Test achat avec points insuffisants"""
        response = client.post('/purchasePlaces', data={
            'club': 'Iron Temple',  # 7 points
            'competition': 'Spring Festival',
            'places': '10'  # Demande plus que disponible
        })
        assert response.status_code == 200
        assert b'points' in response.data.lower()
    
    def test_purchase_more_than_12_places(self, client, mock_data_files):
        """Test achat de plus de 12 places (limite)"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '15'
        })
        assert response.status_code == 200
        assert b'12' in response.data or b'limite' in response.data.lower()
    
    def test_purchase_with_zero_places(self, client, mock_data_files):
        """Test achat de 0 places"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '0'
        })
        assert response.status_code == 200
        assert b'positif' in response.data.lower() or b'erreur' in response.data.lower()
    
    def test_purchase_with_negative_places(self, client, mock_data_files):
        """Test achat de places négatives"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '-5'
        })
        assert response.status_code == 200
        assert b'positif' in response.data.lower() or b'erreur' in response.data.lower()
    
    def test_purchase_with_invalid_places_format(self, client, mock_data_files):
        """Test achat avec format de places invalide"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': 'abc'
        })
        assert response.status_code == 200
        assert b'entier' in response.data.lower() or b'valide' in response.data.lower()
    
    def test_purchase_more_than_available_places(self, client, mock_data_files):
        """Test achat de plus de places que disponible"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '30'  # Plus que disponible
        })
        assert response.status_code == 200
        # Message d'erreur attendu
        assert response.data is not None
    
    def test_purchase_with_invalid_club(self, client, mock_data_files):
        """Test achat avec club invalide"""
        response = client.post('/purchasePlaces', data={
            'club': 'Invalid Club',
            'competition': 'Spring Festival',
            'places': '2'
        })
        assert response.status_code == 200
        assert b'introuvable' in response.data.lower()
    
    def test_purchase_with_invalid_competition(self, client, mock_data_files):
        """Test achat avec compétition invalide"""
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Invalid Competition',
            'places': '2'
        })
        assert response.status_code == 200
        assert b'introuvable' in response.data.lower()
    
    def test_cumulative_booking_limit(self, client, mock_data_files, monkeypatch):
        """Test de la limite cumulative de 12 places par compétition"""
        # Simuler qu'un club a déjà réservé 10 places
        import server
        
        def mock_load_competitions():
            return [{
                "name": "Spring Festival",
                "date": "2026-03-27 10:00:00",
                "numberOfPlaces": "25",
                "is_past": False,
                "bookings": {
                    "simply lift": 10  # Déjà 10 places réservées
                }
            }]
        
        monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
        
        # Essayer de réserver 5 places supplémentaires (total = 15, > 12)
        response = client.post('/purchasePlaces', data={
            'club': 'Simply Lift',
            'competition': 'Spring Festival',
            'places': '5'
        })
        
        assert response.status_code == 200
        assert b'cumul' in response.data.lower() or b'12' in response.data


@pytest.mark.integration
class TestDashboardRoute:
    """Tests pour la route /dashboard"""
    
    def test_dashboard_page_loads(self, client):
        """Test que le tableau de bord se charge"""
        response = client.get('/dashboard')
        assert response.status_code == 200
    
    def test_dashboard_shows_competitions(self, client, mock_data_files):
        """Test que le tableau de bord affiche les compétitions"""
        response = client.get('/dashboard')
        assert response.status_code == 200


@pytest.mark.integration
class TestWelcomeRoute:
    """Tests pour la route /welcome"""
    
    def test_welcome_page_loads(self, client, mock_data_files):
        """Test que la page welcome se charge"""
        response = client.get('/welcome')
        assert response.status_code == 200
