from app import db
import uuid

class User(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(64), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    onboarding_complete = db.Column(db.Boolean, default=False)
    messages = db.relationship('ChatMessage', backref='author', lazy='dynamic')

    def is_onboarding_complete(self):
        return bool(self.name and self.email and self.phone)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'))
    sender = db.Column(db.String(10)) # 'user' or 'bot'
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())