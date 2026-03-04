from . import db
from .employe import Employe

class Manager(Employe):
    __tablename__ = 'managers'
    
    bonus_annuel = db.Column(db.Float, default=0.0)

    # Relations
    role = db.relationship('Role')
    salaire = db.relationship('Salaire', backref=db.backref('manager', uselist=False), single_parent=True, cascade="all, delete-orphan")

    def calculer_salaire(self):
        """
        Polymorphisme : Salaire Base + Bonus Annuel
        """
        if self.salaire:
            return self.salaire.montant_base + self.bonus_annuel
        return 0.0

    def __repr__(self):
        return f'<Manager {self.nom} (Bonus: {self.bonus_annuel})>'
