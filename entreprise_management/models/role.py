from . import db

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))

    @property
    def tous_les_employes(self):
        """
        Agrégation manuelle puisque Employe est abstract (Concrete Table Inheritance).
        Démontre la gestion des relations en POO.
        """
        from .manager import Manager
        from .developpeur import Developpeur
        return Manager.query.filter_by(role_id=self.id).all() + \
               Developpeur.query.filter_by(role_id=self.id).all()

    def __repr__(self):
        return f'<Role {self.nom}>'
