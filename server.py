import json
import ast
if not hasattr(ast, "Str"):
    # Shim complet pour Python 3.12+ avec ancien Werkzeug
    class StrCompat(ast.Constant):
        def __init__(self, s=None, **kwargs):
            if s is not None:
                super().__init__(value=s, **kwargs)
            else:
                super().__init__(**kwargs)
        
        @property
        def s(self):
            return self.value
        
        @s.setter
        def s(self, value):
            self.value = value
    
    ast.Str = StrCompat
from datetime import datetime
from flask import Flask,render_template,request,redirect,flash,url_for,session



place_max = 12

def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions

def saveCompetitions(competitions):
    with open('competitions.json', 'w') as comps:
        json.dump({'competitions': competitions}, comps, indent=4)

def saveClubs(clubs):
    with open('clubs.json', 'w') as c:
        json.dump({'clubs': clubs}, c, indent=4)


app = Flask(__name__)
app.secret_key = 'something_special'

# Les données seront rechargées à chaque requête pour s'assurer qu'elles sont à jour

def _normalize_name(value):
    return value.strip().lower()

def _get_competition_datetime(competition):
    try:
        return datetime.strptime(competition.get('date', ''), "%Y-%m-%d %H:%M:%S")
    except Exception:
        # Date invalide: renvoyer une date très ancienne pour ne pas remonter en haut
        return datetime.min

def _is_competition_past(competition):
    comp_dt = _get_competition_datetime(competition)
    return comp_dt < datetime.now()

def _annotate_competitions_with_past_flag(competitions):
    for comp in competitions:
        comp['is_past'] = _is_competition_past(comp)
    return competitions

def _sort_competitions_by_upcoming_first(competitions):
    # Trier: d'abord les à venir (is_past False), puis les passées (is_past True)
    # Au sein de chaque groupe, trier par date croissante
    return sorted(
        competitions,
        key=lambda c: (c.get('is_past', False), _get_competition_datetime(c))
    )

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
def showSummary():
    clubs = loadClubs()
    competitions = _annotate_competitions_with_past_flag(loadCompetitions())
    competitions = _sort_competitions_by_upcoming_first(competitions)
    club = next((club for club in clubs if club['email'] == request.form['email']), None)
    if club is None:
        flash('Adresse incorrecte')
        return render_template('index.html')
    # Marquer l'utilisateur comme connecté dans la session
    session['club_email'] = club['email']
    session['club_name'] = club['name']
    return render_template('welcome.html',club=club,competitions=competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    clubs = loadClubs()
    competitions = _annotate_competitions_with_past_flag(loadCompetitions())
    competitions = _sort_competitions_by_upcoming_first(competitions)
    foundClub = next((c for c in clubs if c['name'] == club), None)
    foundCompetition = next((c for c in competitions if c['name'] == competition), None)
    if not foundClub or not foundCompetition:
        flash("Compétition ou club introuvable.")
        # Revenir à l'accueil connecté avec un club par défaut si possible
        default_club = clubs[0] if clubs else None
        return render_template('welcome.html', club=default_club, competitions=competitions)
    if foundCompetition.get('is_past'):
        flash("Cette compétition est passée, la réservation n'est plus possible.")
        default_club = foundClub
        return render_template('welcome.html', club=default_club, competitions=competitions)
    # Assurer la structure de réservations et calculer les compteurs utiles
    if 'bookings' not in foundCompetition or not isinstance(foundCompetition.get('bookings'), dict):
        foundCompetition['bookings'] = {}
    # Support both legacy exact-name keys and normalized keys
    legacy_key = foundClub['name']
    norm_key = _normalize_name(foundClub['name'])
    if legacy_key in foundCompetition['bookings'] and norm_key not in foundCompetition['bookings']:
        foundCompetition['bookings'][norm_key] = int(foundCompetition['bookings'].get(legacy_key, 0))
    already_booked = int(foundCompetition['bookings'].get(norm_key, 0))
    place_dispo = int(foundCompetition['numberOfPlaces'])
    remaining_possible = max(0, min(place_max - already_booked, place_dispo))
    return render_template(
        'booking.html',
        club=foundClub,
        competition=foundCompetition,
        alreadyBooked=already_booked,
        remainingPossible=remaining_possible,
        place_max=place_max
    )


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    clubs = loadClubs()
    competitions = _annotate_competitions_with_past_flag(loadCompetitions())
    competitions = _sort_competitions_by_upcoming_first(competitions)
    competition = next((c for c in competitions if c['name'] == request.form['competition']), None)
    club = next((c for c in clubs if c['name'] == request.form['club']), None)
    

    if competition is None or club is None:
        flash("Compétition ou club introuvable.")
        # Retourner à l'écran d'accueil (si club inconnu, choisir le premier s'il existe)
        default_club = clubs[0] if clubs else None
        return render_template('welcome.html', club=default_club, competitions=competitions)
    if competition.get('is_past'):
        flash("Cette compétition est passée, la réservation n'est plus possible.")
        return render_template('welcome.html', club=club, competitions=competitions)

    # Initialiser la structure des réservations cumulatives si absente
    if 'bookings' not in competition or not isinstance(competition.get('bookings'), dict):
        competition['bookings'] = {}

    place_dispo = int(competition['numberOfPlaces'])
    club_points = int(club['points'])
    legacy_key = club['name']
    norm_key = _normalize_name(club['name'])
    # Migrate legacy key if needed
    if legacy_key in competition['bookings'] and norm_key not in competition['bookings']:
        competition['bookings'][norm_key] = int(competition['bookings'].get(legacy_key, 0))
    already_booked = int(competition['bookings'].get(norm_key, 0))
    
    try:
        placesRequired = int(request.form['places'])
    except ValueError:
        flash("Le nombre de places doit être un entier valide.")
        return render_template('welcome.html', club=club, competitions=competitions)

    if placesRequired <= 0:
        flash("Le nombre de places doit être un entier positif.")
    elif place_dispo <= 0:
        flash("Le concours est complet.")
    elif placesRequired > place_dispo:
        flash("Pas assez de place disponible pour cette compétition")
    elif placesRequired > place_max:
        flash(f"Vous ne pouvez pas réserver plus de {place_max} places par compétition")
    elif already_booked + placesRequired > place_max:
        remaining = place_max - already_booked
        remaining = max(0, remaining)
        flash(f"Limite cumulée atteinte: vous avez déjà réservé {already_booked} place(s) pour cette compétition. Il vous reste {remaining} place(s) possible(s) (max {place_max}).")
    elif placesRequired > club_points:
        flash("Votre club ne dispose pas d'assez de points pour cette réservation")
    
    else:
        competition['numberOfPlaces'] = str(place_dispo - placesRequired)
        club['points'] = str(club_points - placesRequired)
        competition['bookings'][norm_key] = already_booked + placesRequired
        flash(f"Réservation réussite pour {placesRequired} place(s)")
        
        # Sauvegarder les modifications
        saveCompetitions(competitions)
        saveClubs(clubs)

    return render_template('welcome.html', club=club, competitions=competitions)


# TODO: Add route for points display



@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/points')
def showPoints():
    clubs = loadClubs()
    is_logged_in = 'club_email' in session
    return render_template('points.html', clubs=clubs, logged_in=is_logged_in)

@app.route('/welcome')
def welcome():
    clubs = loadClubs()
    competitions = _annotate_competitions_with_past_flag(loadCompetitions())
    competitions = _sort_competitions_by_upcoming_first(competitions)
    club = clubs[0] 
    return render_template('welcome.html', club=club, competitions=competitions)

@app.route('/dashboard')
def dashboard():
    clubs = loadClubs()
    competitions = _annotate_competitions_with_past_flag(loadCompetitions())
    return render_template('dashboard.html', competitions=competitions, clubs=clubs)
