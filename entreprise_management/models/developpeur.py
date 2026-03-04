from . import db
from .employe import Employe

class Developpeur(Employe):
    __tablename__ = 'developpeurs'
    
    prime_projet = db.Column(db.Float, default=0.0)
    langage_principal = db.Column(db.String(50))

    # Relations 
    role = db.relationship('Role')
    salaire = db.relationship('Salaire', backref=db.backref('developpeur', uselist=False), single_parent=True, cascade="all, delete-orphan")

    def calculer_salaire(self):
        """
        Polymorphisme : Salaire Base + Prime Projet
        """
        if self.salaire:
            return self.salaire.montant_base + self.prime_projet
        return 0.0

    def __repr__(self):
        return f'<Developpeur {self.nom} (Prime: {self.prime_projet})>'
