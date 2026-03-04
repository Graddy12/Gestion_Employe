from . import db

class Salaire(db.Model):
    """
    Modèle Salaire - Encapsulation des données de paie.
    """
    __tablename__ = 'salaires'
    
    id = db.Column(db.Integer, primary_key=True)
    montant_base = db.Column(db.Float, nullable=False, default=2500.0)
    prime = db.Column(db.Float, default=0.0)

    def __repr__(self):
        return f'<Salaire {self.montant_base} + {self.prime}>'
