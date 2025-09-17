from flask import Blueprint, request, jsonify, render_template
from app import db
from app.models import User, ChatMessage
from app.services.rag_service import rag_service_instance
import re

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/chat', methods=['POST'])
def chat():
    data = request.json
    session_id = data.get('session_id')
    user_message = data.get('message', '').strip()

    if not session_id:
        return jsonify({'error': 'Session ID is required'}), 400

    # Find or create user session
    user = User.query.get(session_id)
    if not user:
        user = User(id=session_id)
        db.session.add(user)
        db.session.commit()
        # Initial greeting for new sessions
        bot_response = "Hello! I'm an AI assistant for Occams Advisory. I can answer your questions about the company. First, let's get you onboarded. What's your full name?"
        return jsonify({'response': bot_response})

    # Save user message
    db.session.add(ChatMessage(user_id=session_id, sender='user', message=user_message))
    db.session.commit()

    bot_response = process_chat(user, user_message)

    # Save bot response
    db.session.add(ChatMessage(user_id=session_id, sender='bot', message=bot_response))
    db.session.commit()
    
    return jsonify({'response': bot_response})

def process_chat(user, message):
    """Handles the main chat logic for onboarding and Q&A."""
    if not user.is_onboarding_complete():
        # --- Onboarding Logic ---
        if not user.name:
            user.name = message
            db.session.commit()
            return "Thanks, {}! What's your email address?".format(message.split(' ')[0])
        
        elif not user.email:
            if re.match(r"[^@]+@[^@]+\.[^@]+", message):
                user.email = message
                db.session.commit()
                return "Great! Finally, what's your phone number?"
            else:
                # Nudge user if they ask a question instead of providing info [cite: 8]
                answer = rag_service_instance.query(message)
                return f"{answer}\n\nTo continue onboarding, please provide a valid email address."
        
        elif not user.phone:
            # Basic phone validation
            if re.match(r"^\+?1?\d{9,15}$", message.replace(" ","")):
                user.phone = message
                user.onboarding_complete = True
                db.session.commit()
                return "Thank you! You're all set up. How can I help you with Occams Advisory today?"
            else:
                answer = rag_service_instance.query(message)
                return f"{answer}\n\nTo finish onboarding, could you please provide a valid phone number?"
    
    # --- Q&A Logic (after onboarding) ---
    return rag_service_instance.query(message)