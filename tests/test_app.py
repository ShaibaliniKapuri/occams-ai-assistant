import pytest
from app import create_app, db
from app.models import User
import uuid

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_onboarding_flow(client):
    session_id = str(uuid.uuid4())
    
    # Start chat and send name
    rv = client.post('/chat', json={'session_id': session_id, 'message': 'Test User'})
    assert rv.status_code == 200
    assert b'What\'s your email address?' in rv.data

    # Send valid email [cite: 32]
    rv = client.post('/chat', json={'session_id': session_id, 'message': 'test@example.com'})
    assert rv.status_code == 200
    assert b'what\'s your phone number?' in rv.data

    # Send valid phone [cite: 32]
    rv = client.post('/chat', json={'session_id': session_id, 'message': '1234567890'})
    assert rv.status_code == 200
    assert b'You\'re all set up' in rv.data
    
    with client.application.app_context():
        user = User.query.get(session_id)
        assert user.onboarding_complete is True

def test_unknown_question_fallback(client, mocker):
    # Mock the RAG service to return the "unknown" message [cite: 33]
    mocker.patch(
        'app.routes.rag_service_instance.query', 
        return_value="I do not have information on that."
    )
    
    session_id = str(uuid.uuid4())
    # Complete onboarding first
    client.post('/chat', json={'session_id': session_id, 'message': 'Test User'})
    client.post('/chat', json={'session_id': session_id, 'message': 'test@example.com'})
    client.post('/chat', json={'session_id': session_id, 'message': '1234567890'})

    # Ask an unknown question
    rv = client.post('/chat', json={'session_id': session_id, 'message': 'What is the color of the sky?'})
    assert b'I do not have information on that' in rv.data

def test_onboarding_nudge(client, mocker):
    # Mock RAG to provide a generic answer [cite: 34]
    mocker.patch(
        'app.routes.rag_service_instance.query', 
        return_value="Occams Advisory provides various services."
    )
    
    session_id = str(uuid.uuid4())
    # Start onboarding
    client.post('/chat', json={'session_id': session_id, 'message': 'Test User'})
    
    # Ask a question instead of providing email
    rv = client.post('/chat', json={'session_id': session_id, 'message': 'What services do you offer?'})
    assert rv.status_code == 200
    # Check for the RAG answer AND the nudge
    assert b'Occams Advisory provides various services.' in rv.data
    assert b'To continue onboarding, please provide a valid email address.' in rv.data