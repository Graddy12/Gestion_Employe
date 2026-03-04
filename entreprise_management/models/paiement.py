from . import db
from datetime import datetime

class Paiement(db.Model):
    __tablename__ = 'paiements'
    
    id = db.Column(db.Integer, primary_key=True)
    date_paiement = db.Column(db.DateTime, default=datetime.utcnow)
    montant = db.Column(db.Float, nullable=False)
    type_employe = db.Column(db.String(50)) # 'Manager' ou 'Developpeur'
    employe_id = db.Column(db.Integer, nullable=False)
    employe_nom = db.Column(db.String(200)) # Pour garder une trace si l'employé est supprimé

    def __repr__(self):
        return f'<Paiement {self.montant}€ le {self.date_paiement}>'
