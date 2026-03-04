from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db
from models.user import User
from models.role import Role
from models.salaire import Salaire
from models.manager import Manager
from models.developpeur import Developpeur
from models.paiement import Paiement
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(Config)

# Initialisation DB
db.init_app(app)

# Initialisation Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialisation des données
with app.app_context():
    db.create_all()
    # Utilisateur par défaut
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', full_name='Administrateur')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
    # Rôles par défaut
    if not Role.query.first():
        roles = [
            Role(nom="Directeur", description="Gestion stratégique"),
            Role(nom="Lead Developer", description="Expert technique"),
            Role(nom="Comptable", description="Gestion financière")
        ]
        db.session.bulk_save_objects(roles)
        db.session.commit()

# --- AUTH ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and user.check_password(request.form.get('password')):
            login_user(user)
            return redirect(url_for('index'))
        flash('Identifiants invalides.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- DASHBOARD ---

@app.route('/')
@login_required
def index():
    managers = Manager.query.all()
    devs = Developpeur.query.all()
    total_emp = len(managers) + len(devs)
    
    # Masse salariale (calculée via polymorphisme)
    masse_salariale = sum(e.calculer_salaire() for e in (managers + devs))
    
    # Stats par rôle
    stats_role = db.session.query(Role.nom, func.count(Role.id)).join(Manager, Role.id == Manager.role_id).group_by(Role.nom).all()
    stats_role_dev = db.session.query(Role.nom, func.count(Role.id)).join(Developpeur, Role.id == Developpeur.role_id).group_by(Role.nom).all()
    
    # Fusion des stats
    roles_summary = {}
    for r, c in stats_role + stats_role_dev:
        roles_summary[r] = roles_summary.get(r, 0) + c

    return render_template('index.html', 
                          total_emp=total_emp, 
                          masse_salariale=masse_salariale,
                          roles_summary=roles_summary)

# --- CRUD EMPLOYES ---

@app.route('/employes')
@login_required
def list_employes():
    managers = Manager.query.all()
    developpeurs = Developpeur.query.all()
    roles = Role.query.all()
    return render_template('employes.html', employes=managers + developpeurs, roles=roles)

@app.route('/employes/add', methods=['POST'])
@login_required
def add_employe():
    type_emp = request.form.get('type_employe')
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')
    role_id = request.form.get('role_id')
    
    montant_base = float(request.form.get('montant_base', 0))
    
    nouveau_salaire = Salaire(montant_base=montant_base)
    db.session.add(nouveau_salaire)
    db.session.flush()
    
    if type_emp == 'manager':
        bonus = float(request.form.get('bonus_annuel', 0))
        nouvel_emp = Manager(nom=nom, prenom=prenom, email=email, role_id=role_id, 
                             salaire_id=nouveau_salaire.id, bonus_annuel=bonus)
    else:
        prime = float(request.form.get('prime_projet', 0))
        langage = request.form.get('langage_principal', '-')
        nouvel_emp = Developpeur(nom=nom, prenom=prenom, email=email, role_id=role_id, 
                                 salaire_id=nouveau_salaire.id, prime_projet=prime, langage_principal=langage)
            
    db.session.add(nouvel_emp)
    db.session.commit()
    flash("Employé ajouté.")
    return redirect(url_for('list_employes'))

@app.route('/employes/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_employe(id):
    emp = Manager.query.get(id) or Developpeur.query.get(id)
    if request.method == 'POST':
        emp.nom = request.form.get('nom')
        emp.prenom = request.form.get('prenom')
        emp.email = request.form.get('email')
        emp.role_id = request.form.get('role_id')
        if emp.salaire:
            emp.salaire.montant_base = float(request.form.get('montant_base', 0))
        
        if isinstance(emp, Manager):
            emp.bonus_annuel = float(request.form.get('bonus_annuel', 0))
        else:
            emp.prime_projet = float(request.form.get('prime_projet', 0))
            emp.langage_principal = request.form.get('langage_principal')
            
        db.session.commit()
        flash("Modifications enregistrées.")
        return redirect(url_for('list_employes'))
    
    roles = Role.query.all()
    all_emp = Manager.query.all() + Developpeur.query.all()
    return render_template('employes.html', employes=all_emp, roles=roles, edit_emp=emp)

@app.route('/employes/delete/<int:id>')
@login_required
def delete_employe(id):
    emp = Manager.query.get(id) or Developpeur.query.get(id)
    if emp:
        db.session.delete(emp)
        db.session.commit()
        flash("Dossier supprimé.")
    return redirect(url_for('list_employes'))

# --- CRUD ROLES ---

@app.route('/roles')
@login_required
def list_roles():
    roles = Role.query.all()
    return render_template('roles.html', roles=roles)

@app.route('/roles/add', methods=['POST'])
@login_required
def add_role():
    nouveau_role = Role(nom=request.form.get('nom'), description=request.form.get('description'))
    db.session.add(nouveau_role)
    db.session.commit()
    flash("Rôle ajouté.")
    return redirect(url_for('list_roles'))

@app.route('/roles/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_role(id):
    role_to_edit = Role.query.get_or_404(id)
    if request.method == 'POST':
        role_to_edit.nom = request.form.get('nom')
        role_to_edit.description = request.form.get('description')
        db.session.commit()
        flash("Rôle mis à jour.")
        return redirect(url_for('list_roles'))
    roles = Role.query.all()
    return render_template('roles.html', roles=roles, edit_role=role_to_edit)

@app.route('/roles/delete/<int:id>')
@login_required
def delete_role(id):
    role = Role.query.get_or_404(id)
    db.session.delete(role)
    db.session.commit()
    flash("Rôle supprimé.")
    return redirect(url_for('list_roles'))

# --- PAIEMENTS ---

@app.route('/paiements')
@login_required
def list_paiements():
    all_emp = Manager.query.all() + Developpeur.query.all()
    historique = Paiement.query.order_by(Paiement.date_paiement.desc()).all()
    return render_template('paiements.html', employes=all_emp, historique=historique)

@app.route('/paiements/valider/<type_emp>/<int:id>')
@login_required
def valider_paiement(type_emp, id):
    emp = Manager.query.get(id) if type_emp == 'Manager' else Developpeur.query.get(id)
    if emp:
        montant = emp.calculer_salaire()
        nouveau_p = Paiement(
            montant=montant,
            type_employe=type_emp,
            employe_id=id,
            employe_nom=f"{emp.prenom} {emp.nom}"
        )
        db.session.add(nouveau_p)
        db.session.commit()
        flash(f"Paiement de {montant}€ validé pour {emp.prenom} {emp.nom}.")
    return redirect(url_for('list_paiements'))

if __name__ == '__main__':
    app.run(debug=True)
