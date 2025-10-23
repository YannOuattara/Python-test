"""Tests d'intégration pour les routes d'authentification"""
import pytest
from flask import session


@pytest.mark.integration
class TestIndexRoute:
    """Tests pour la route /"""
    
    def test_index_page_loads(self, client):
        """Test que la page d'accueil se charge correctement"""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_index_contains_form(self, client):
        """Test que la page d'accueil contient un formulaire"""
        response = client.get('/')
        assert b'email' in response.data.lower()


@pytest.mark.integration
class TestShowSummaryRoute:
    """Tests pour la route /showSummary"""
    
    def test_show_summary_with_valid_email(self, client, mock_data_files):
        """Test connexion avec email valide"""
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        # Vérifier que l'email ou les informations du club sont affichées
        assert b'john@simplylift.co' in response.data or b'Points available' in response.data
    
    def test_show_summary_with_invalid_email(self, client, mock_data_files):
        """Test connexion avec email invalide"""
        response = client.post('/showSummary', data={
            'email': 'invalid@email.com'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Adresse incorrecte' in response.data
    
    def test_show_summary_sets_session(self, client, mock_data_files):
        """Test que showSummary définit la session correctement"""
        with client:
            response = client.post('/showSummary', data={
                'email': 'john@simplylift.co'
            })
            
            assert 'club_email' in session
            assert session['club_email'] == 'john@simplylift.co'
            assert 'club_name' in session
            assert session['club_name'] == 'Simply Lift'
    
    def test_show_summary_displays_competitions(self, client, mock_data_files):
        """Test que les compétitions sont affichées"""
        response = client.post('/showSummary', data={
            'email': 'john@simplylift.co'
        })
        
        assert response.status_code == 200
        # Vérifier que des compétitions sont affichées
        assert b'Spring Festival' in response.data or b'competition' in response.data.lower()


@pytest.mark.integration
class TestLogoutRoute:
    """Tests pour la route /logout"""
    
    def test_logout_clears_session(self, client, authenticated_session):
        """Test que logout efface la session"""
        with client:
            # Vérifier que la session existe avant
            with client.session_transaction() as sess:
                sess['club_email'] = 'test@test.com'
            
            # Déconnexion
            response = client.get('/logout', follow_redirects=True)
            
            # Vérifier que la session est vide
            assert 'club_email' not in session
    
    def test_logout_redirects_to_index(self, client):
        """Test que logout redirige vers l'index"""
        response = client.get('/logout')
        assert response.status_code == 302
        assert '/' in response.location


@pytest.mark.integration
class TestPointsRoute:
    """Tests pour la route /points"""
    
    def test_points_page_loads(self, client):
        """Test que la page des points se charge"""
        response = client.get('/points')
        assert response.status_code == 200
    
    def test_points_page_shows_clubs(self, client, mock_data_files):
        """Test que la page des points affiche les clubs"""
        response = client.get('/points')
        assert response.status_code == 200
        assert b'Simply Lift' in response.data or b'club' in response.data.lower()
    
    def test_points_accessible_without_login(self, client):
        """Test que la page des points est accessible sans connexion"""
        response = client.get('/points')
        assert response.status_code == 200
    
    def test_points_accessible_with_login(self, client, mock_data_files):
        """Test que la page des points est accessible après connexion"""
        # Connexion d'abord
        client.post('/showSummary', data={'email': 'john@simplylift.co'})
        
        # Accès à la page des points
        response = client.get('/points')
        assert response.status_code == 200
        assert b'club' in response.data.lower() or b'points' in response.data.lower()


@pytest.mark.integration
class TestAllRoutesAccessibility:
    """Tests d'accessibilité de toutes les routes"""
    
    def test_all_get_routes_respond(self, client, mock_data_files):
        """Test que toutes les routes GET répondent"""
        routes = [
            '/',
            '/points',
            '/welcome',
            '/dashboard',
            '/logout'
        ]
        
        for route in routes:
            response = client.get(route)
            assert response.status_code in [200, 302], f"Route {route} failed"
    
    def test_authenticated_routes(self, client, mock_data_files):
        """Test des routes après authentification"""
        # Connexion
        client.post('/showSummary', data={'email': 'john@simplylift.co'})
        
        # Test routes accessibles après connexion
        routes = [
            '/welcome',
            '/points',
            '/dashboard'
        ]
        
        for route in routes:
            response = client.get(route)
            assert response.status_code == 200, f"Route {route} failed after login"
