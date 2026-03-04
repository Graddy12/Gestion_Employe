from . import db
from abc import ABC, abstractmethod

class Employe(db.Model):
    """
    Classe Abstraite Employe.
    Démontre :
    - Abstraction : methodes abstraites (calculer_salaire)
    - Encapsulation : Attributs communs
    - Héritage : Classe de base pour Manager et Developpeur
    """
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    departement = db.Column(db.String(100))
    
    # Relation One-to-Many with Role
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    
    # Relation One-to-One with Salaire (via FK ici)
    salaire_id = db.Column(db.Integer, db.ForeignKey('salaires.id'), nullable=True)
    # relationship sera défini dans les sous-classes pour pointer vers les bons backrefs si besoin

    @abstractmethod
    def calculer_salaire(self):
        """
        Méthode abstraite - Abstraction.
        Redéfinie dans les sous-classes (Polymorphisme).
        """
        pass

    def __repr__(self):
        return f'<{self.__class__.__name__} {self.nom} {self.prenom}>'
