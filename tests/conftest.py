"""Configuration commune pour tous les tests pytest"""
import pytest
import json
import os
import tempfile
import shutil
from server import app as flask_app


@pytest.fixture
def app():
    """Créer une instance de l'application Flask pour les tests"""
    flask_app.config.update({
        'TESTING': True,
        'SECRET_KEY': 'test_secret_key',
        'WTF_CSRF_ENABLED': False
    })
    yield flask_app


@pytest.fixture
def client(app):
    """Client de test Flask"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Runner CLI pour les tests"""
    return app.test_cli_runner()


@pytest.fixture
def sample_clubs():
    """Données de clubs pour les tests"""
    return [
        {
            "name": "Simply Lift",
            "email": "john@simplylift.co",
            "points": "13"
        },
        {
            "name": "Iron Temple",
            "email": "admin@irontemple.com",
            "points": "7"
        },
        {
            "name": "She Lifts",
            "email": "kate@shelifts.co.uk",
            "points": "12"
        }
    ]


@pytest.fixture
def sample_competitions():
    """Données de compétitions pour les tests"""
    return [
        {
            "name": "Spring Festival",
            "date": "2026-03-27 10:00:00",
            "numberOfPlaces": "25",
            "is_past": False
        },
        {
            "name": "Fall Classic",
            "date": "2020-10-22 13:30:00",
            "numberOfPlaces": "13",
            "is_past": True
        }
    ]


@pytest.fixture
def temp_clubs_file(sample_clubs, tmpdir):
    """Créer un fichier clubs.json temporaire pour les tests"""
    clubs_file = tmpdir.join("clubs.json")
    clubs_file.write(json.dumps({"clubs": sample_clubs}, indent=4))
    return str(clubs_file)


@pytest.fixture
def temp_competitions_file(sample_competitions, tmpdir):
    """Créer un fichier competitions.json temporaire pour les tests"""
    comps_file = tmpdir.join("competitions.json")
    comps_file.write(json.dumps({"competitions": sample_competitions}, indent=4))
    return str(comps_file)


@pytest.fixture
def mock_data_files(monkeypatch, temp_clubs_file, temp_competitions_file):
    """Remplacer les fichiers JSON par des fichiers temporaires"""
    import server
    
    original_load_clubs = server.loadClubs
    original_load_competitions = server.loadCompetitions
    original_save_clubs = server.saveClubs
    original_save_competitions = server.saveCompetitions
    
    def mock_load_clubs():
        with open(temp_clubs_file) as c:
            return json.load(c)['clubs']
    
    def mock_load_competitions():
        with open(temp_competitions_file) as comps:
            return json.load(comps)['competitions']
    
    def mock_save_clubs(clubs):
        with open(temp_clubs_file, 'w') as c:
            json.dump({'clubs': clubs}, c, indent=4)
    
    def mock_save_competitions(competitions):
        with open(temp_competitions_file, 'w') as comps:
            json.dump({'competitions': competitions}, comps, indent=4)
    
    monkeypatch.setattr(server, 'loadClubs', mock_load_clubs)
    monkeypatch.setattr(server, 'loadCompetitions', mock_load_competitions)
    monkeypatch.setattr(server, 'saveClubs', mock_save_clubs)
    monkeypatch.setattr(server, 'saveCompetitions', mock_save_competitions)
    
    yield
    
    # Restaurer les fonctions originales
    monkeypatch.setattr(server, 'loadClubs', original_load_clubs)
    monkeypatch.setattr(server, 'loadCompetitions', original_load_competitions)
    monkeypatch.setattr(server, 'saveClubs', original_save_clubs)
    monkeypatch.setattr(server, 'saveCompetitions', original_save_competitions)


@pytest.fixture
def authenticated_session(client, sample_clubs):
    """Session authentifiée avec un club"""
    with client.session_transaction() as sess:
        sess['club_email'] = sample_clubs[0]['email']
        sess['club_name'] = sample_clubs[0]['name']
    return client
