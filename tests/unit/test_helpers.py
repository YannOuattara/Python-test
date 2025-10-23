"""Tests unitaires pour les fonctions helpers de server.py"""
import pytest
from datetime import datetime
from server import (
    _normalize_name,
    _get_competition_datetime,
    _is_competition_past,
    _annotate_competitions_with_past_flag,
    _sort_competitions_by_upcoming_first
)


@pytest.mark.unit
class TestNormalizeName:
    """Tests pour la fonction _normalize_name"""
    
    def test_normalize_simple_name(self):
        """Test normalisation d'un nom simple"""
        assert _normalize_name("Simply Lift") == "simply lift"
    
    def test_normalize_with_leading_spaces(self):
        """Test normalisation avec espaces au début"""
        assert _normalize_name("  Iron Temple") == "iron temple"
    
    def test_normalize_with_trailing_spaces(self):
        """Test normalisation avec espaces à la fin"""
        assert _normalize_name("She Lifts  ") == "she lifts"
    
    def test_normalize_with_both_spaces(self):
        """Test normalisation avec espaces des deux côtés"""
        assert _normalize_name("  Power Gym  ") == "power gym"
    
    def test_normalize_mixed_case(self):
        """Test normalisation avec casse mixte"""
        assert _normalize_name("ElItE FiTnEsS") == "elite fitness"
    
    def test_normalize_already_normalized(self):
        """Test normalisation d'un nom déjà normalisé"""
        assert _normalize_name("simple name") == "simple name"


@pytest.mark.unit
class TestGetCompetitionDatetime:
    """Tests pour la fonction _get_competition_datetime"""
    
    def test_valid_date_format(self):
        """Test avec une date valide"""
        competition = {"date": "2025-03-27 10:00:00"}
        result = _get_competition_datetime(competition)
        assert isinstance(result, datetime)
        assert result.year == 2025
        assert result.month == 3
        assert result.day == 27
    
    def test_invalid_date_format(self):
        """Test avec un format de date invalide"""
        competition = {"date": "invalid-date"}
        result = _get_competition_datetime(competition)
        assert result == datetime.min
    
    def test_missing_date_key(self):
        """Test avec clé date manquante"""
        competition = {}
        result = _get_competition_datetime(competition)
        assert result == datetime.min
    
    def test_empty_date_string(self):
        """Test avec chaîne de date vide"""
        competition = {"date": ""}
        result = _get_competition_datetime(competition)
        assert result == datetime.min


@pytest.mark.unit
class TestIsCompetitionPast:
    """Tests pour la fonction _is_competition_past"""
    
    def test_past_competition(self):
        """Test avec une compétition passée"""
        competition = {"date": "2020-01-01 10:00:00"}
        assert _is_competition_past(competition) is True
    
    def test_future_competition(self):
        """Test avec une compétition future"""
        competition = {"date": "2030-12-31 23:59:59"}
        assert _is_competition_past(competition) is False
    
    def test_invalid_date_competition(self):
        """Test avec une date invalide (considérée comme passée)"""
        competition = {"date": "invalid"}
        assert _is_competition_past(competition) is True


@pytest.mark.unit
class TestAnnotateCompetitionsWithPastFlag:
    """Tests pour la fonction _annotate_competitions_with_past_flag"""
    
    def test_annotate_mixed_competitions(self):
        """Test annotation d'une liste mixte de compétitions"""
        competitions = [
            {"name": "Past", "date": "2020-01-01 10:00:00"},
            {"name": "Future", "date": "2030-12-31 10:00:00"}
        ]
        result = _annotate_competitions_with_past_flag(competitions)
        
        assert result[0]['is_past'] is True
        assert result[1]['is_past'] is False
    
    def test_annotate_empty_list(self):
        """Test annotation d'une liste vide"""
        result = _annotate_competitions_with_past_flag([])
        assert result == []


@pytest.mark.unit
class TestSortCompetitionsByUpcomingFirst:
    """Tests pour la fonction _sort_competitions_by_upcoming_first"""
    
    def test_sort_upcoming_before_past(self):
        """Test tri avec compétitions à venir avant passées"""
        competitions = [
            {"name": "Past1", "date": "2020-01-01 10:00:00", "is_past": True},
            {"name": "Future1", "date": "2030-06-15 10:00:00", "is_past": False},
            {"name": "Future2", "date": "2030-01-10 10:00:00", "is_past": False}
        ]
        
        result = _sort_competitions_by_upcoming_first(competitions)
        
        # Les futures doivent être avant les passées
        assert result[0]['name'] == "Future2"  # Plus proche
        assert result[1]['name'] == "Future1"
        assert result[2]['name'] == "Past1"
    
    def test_sort_only_future(self):
        """Test tri avec seulement des compétitions futures"""
        competitions = [
            {"name": "Future2", "date": "2030-12-31 10:00:00", "is_past": False},
            {"name": "Future1", "date": "2030-01-01 10:00:00", "is_past": False}
        ]
        
        result = _sort_competitions_by_upcoming_first(competitions)
        
        assert result[0]['name'] == "Future1"
        assert result[1]['name'] == "Future2"
    
    def test_sort_only_past(self):
        """Test tri avec seulement des compétitions passées"""
        competitions = [
            {"name": "Past2", "date": "2020-12-31 10:00:00", "is_past": True},
            {"name": "Past1", "date": "2020-01-01 10:00:00", "is_past": True}
        ]
        
        result = _sort_competitions_by_upcoming_first(competitions)
        
        assert result[0]['name'] == "Past1"
        assert result[1]['name'] == "Past2"
