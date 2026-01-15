import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_saiai.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def db():
    """Create test database session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session(db):
    """Create database session for testing."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    """Create test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_root_endpoint(client):
    """Test the root API endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "saiAI Video Scene Search API"
    assert response.json()["brand"] == "saiAI"

def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "saiAI"

def test_user_registration(client, db_session):
    """Test user registration."""
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123"
    }
    
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 200
    
    user_response = response.json()
    assert user_response["email"] == user_data["email"]
    assert user_response["username"] == user_data["username"]
    assert "id" in user_response
    assert user_response["is_active"] == True

def test_user_login(client, db_session):
    """Test user login."""
    # First register a user
    user_data = {
        "email": "login@example.com",
        "username": "loginuser",
        "password": "loginpassword123"
    }
    client.post("/api/v1/auth/register", json=user_data)
    
    # Now login
    login_data = {"username": "login@example.com", "password": "loginpassword123"}
    response = client.post("/api/v1/auth/login", data=login_data)
    
    assert response.status_code == 200
    token_response = response.json()
    assert "access_token" in token_response
    assert token_response["token_type"] == "bearer"

def test_search_endpoint(client):
    """Test search endpoint."""
    response = client.get("/api/v1/search?q=test")
    assert response.status_code == 200
    
    search_response = response.json()
    assert "query" in search_response
    assert "total_results" in search_response
    assert "results" in search_response
    assert search_response["query"] == "test"

def test_get_all_content(client):
    """Test get all content endpoint."""
    response = client.get("/api/v1/search/all")
    assert response.status_code == 200
    
    content_response = response.json()
    assert "videos" in content_response
    assert "scenes" in content_response
    assert "total_videos" in content_response
    assert "total_scenes" in content_response

def test_video_endpoints(client):
    """Test video endpoints."""
    # Test get videos
    response = client.get("/api/v1/videos/")
    assert response.status_code == 200
    
    videos_response = response.json()
    assert isinstance(videos_response, list)

def test_scene_endpoints(client):
    """Test scene endpoints."""
    # Test scene detection with non-existent video
    response = client.post("/api/v1/scenes/detect/999")
    assert response.status_code == 404

def test_api_docs(client):
    """Test API documentation endpoints."""
    # Test Swagger docs
    response = client.get("/docs")
    assert response.status_code == 200
    
    # Test ReDoc
    response = client.get("/redoc")
    assert response.status_code == 200