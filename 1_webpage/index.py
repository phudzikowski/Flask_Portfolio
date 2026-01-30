from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy  # Importujemy obsługę bazy
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'moj_bardzo_tajny_klucz'

# 1. KONFIGURACJA BAZY DANYCH
# Ustalamy ścieżkę do pliku baza.db w folderze projektu
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'baza.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicjalizacja bazy
db = SQLAlchemy(app)

# 2. MODEL DANYCH (TABELA UŻYTKOWNIKÓW)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# 3. TWORZENIE PLIKU BAZY
with app.app_context():
    db.create_all()

# TRASY

@app.route('/')
def home():
    title = "Strona Główna"
    return render_template('index.html', title=title)

@app.route('/about-me')
def about():
    user_info = {
        "name": "Patryk",
        "description": "Stworzyłem swoją pierwszą stronę."
    }
    skills = ["Python", "Flask", "SQLAlchemy", "Bootstrap", "HTML", "Git"]
    
    # ALGORYTM + OBSŁUGA WYJĄTKÓW
    try:
        sort_order = request.args.get('sort')
        if sort_order == 'az':
            skills.sort()
        elif sort_order == 'za':
            skills.sort(reverse=True)
    except Exception as e:
        print(f"Błąd sortowania: {e}")

    return render_template('about.html', title="O mnie", user=user_info, skills=skills)

@app.route('/contact')
def contact():
    return render_template('contact.html', title="Kontakt")

# REJESTRACJA (Żebyś mógł dodać użytkownika do bazy)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Sprawdzamy czy user już jest w bazie
        user_exists = User.query.filter_by(username=username).first()
        
        if user_exists:
            flash('Taki użytkownik już istnieje!', 'danger')
        else:
            new_user = User(username=username, password=password)
            db.session.add(new_user)
            db.session.commit()
            flash('Konto założone! Możesz się zalogować.', 'success')
            return redirect(url_for('login'))

    return render_template('register.html', title="Rejestracja")

# LOGOWANIE (Korzystające z bazy danych)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Szukamy użytkownika w bazie (zamiast sztywnego admin/admin)
        user = User.query.filter_by(username=username).first()

        if user and user.password == password:
            flash(f'Witaj ponownie, {user.username}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Błędny login lub hasło!', 'danger')

    return render_template('login.html', title="Logowanie")

if __name__ == '__main__':
    app.run(debug=True, port=5001)