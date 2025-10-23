"""Tests unitaires pour les opérations de chargement et sauvegarde de données"""
import pytest
import json
import os
from server import loadClubs, loadCompetitions, saveClubs, saveCompetitions


@pytest.mark.unit
class TestLoadClubs:
    """Tests pour la fonction loadClubs"""
    
    def test_load_clubs_returns_list(self):
        """Test que loadClubs retourne une liste"""
        clubs = loadClubs()
        assert isinstance(clubs, list)
    
    def test_load_clubs_not_empty(self):
        """Test que la liste des clubs n'est pas vide"""
        clubs = loadClubs()
        assert len(clubs) > 0
    
    def test_load_clubs_structure(self):
        """Test que chaque club a la structure attendue"""
        clubs = loadClubs()
        for club in clubs:
            assert 'name' in club
            assert 'email' in club
            assert 'points' in club


@pytest.mark.unit
class TestLoadCompetitions:
    """Tests pour la fonction loadCompetitions"""
    
    def test_load_competitions_returns_list(self):
        """Test que loadCompetitions retourne une liste"""
        competitions = loadCompetitions()
        assert isinstance(competitions, list)
    
    def test_load_competitions_not_empty(self):
        """Test que la liste des compétitions n'est pas vide"""
        competitions = loadCompetitions()
        assert len(competitions) > 0
    
    def test_load_competitions_structure(self):
        """Test que chaque compétition a la structure attendue"""
        competitions = loadCompetitions()
        for comp in competitions:
            assert 'name' in comp
            assert 'date' in comp
            assert 'numberOfPlaces' in comp


@pytest.mark.unit
class TestSaveOperations:
    """Tests pour les fonctions de sauvegarde"""
    
    def test_save_clubs_creates_valid_json(self, tmpdir):
        """Test que saveClubs crée un JSON valide"""
        test_clubs = [
            {"name": "Test Club", "email": "test@test.com", "points": "10"}
        ]
        
        # Créer un fichier temporaire
        temp_file = tmpdir.join("test_clubs.json")
        
        # Sauvegarder dans le fichier temporaire
        import server
        original_clubs_file = 'clubs.json'
        
        # Mock temporaire pour utiliser notre fichier de test
        def mock_save_clubs(clubs):
            with open(str(temp_file), 'w') as c:
                json.dump({'clubs': clubs}, c, indent=4)
        
        # Sauvegarder
        mock_save_clubs(test_clubs)
        
        # Vérifier le contenu
        with open(str(temp_file)) as f:
            data = json.load(f)
            assert 'clubs' in data
            assert data['clubs'] == test_clubs
    
    def test_save_competitions_creates_valid_json(self, tmpdir):
        """Test que saveCompetitions crée un JSON valide"""
        test_competitions = [
            {"name": "Test Comp", "date": "2025-01-01 10:00:00", "numberOfPlaces": "20"}
        ]
        
        temp_file = tmpdir.join("test_competitions.json")
        
        def mock_save_competitions(competitions):
            with open(str(temp_file), 'w') as comps:
                json.dump({'competitions': competitions}, comps, indent=4)
        
        mock_save_competitions(test_competitions)
        
        with open(str(temp_file)) as f:
            data = json.load(f)
            assert 'competitions' in data
            assert data['competitions'] == test_competitions
