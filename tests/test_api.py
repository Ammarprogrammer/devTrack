"""
TEST FILE - Contains 5 tests for my API
Run with: uv run pytest -v
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app  # Your FastAPI app
from app.database import engine, get_session
from sqlmodel import SQLModel, Session

# Create test client
client = TestClient(app)

# Setup: Create database tables before tests
@pytest.fixture(autouse=True)
def setup_database():
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)

# ============================================
# TEST 1: Register User
# ============================================
def test_1_register_user():
    """Test that a new user can register"""
    print("\n📝 TEST 1: Registering new user...")
    
    response = client.post("/auth/register", json={
        "name": "Test Student",
        "email": "student@test.com",
        "password": "password123"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "student@test.com"
    assert "id" in data
    assert "hashed_password" not in data  # Password should NOT be returned!
    
    print("✅ TEST 1 PASSED: User registered successfully!")
    return data

# ============================================
# TEST 2: Login User
# ============================================
def test_2_login_user():
    """Test that a registered user can login"""
    print("\n🔐 TEST 2: Logging in user...")
    
    # First register a user
    client.post("/auth/register", json={
        "name": "Login Test",
        "email": "login@test.com",
        "password": "secret123"
    })
    
    # Now try to login
    response = client.post("/auth/login", 
        data={  # Note: 'data' not 'json' for OAuth2 form!
            "username": "login@test.com",
            "password": "secret123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    
    print("✅ TEST 2 PASSED: User logged in successfully!")
    return data["access_token"]

# ============================================
# TEST 3: Create Project
# ============================================
def test_3_create_project():
    """Test that authenticated user can create a project"""
    print("\n📁 TEST 3: Creating a new project...")
    
    # First get a token
    client.post("/auth/register", json={
        "name": "Project Creator",
        "email": "project@test.com",
        "password": "test123"
    })
    
    login_response = client.post("/auth/login",
        data={
            "username": "project@test.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Create a project
    response = client.post("/projects/",
        json={
            "name": "My Test Project",
            "description": "This is a test project for my API"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "My Test Project"
    assert "id" in data
    assert data["description"] == "This is a test project for my API"
    
    print("✅ TEST 3 PASSED: Project created successfully!")
    return data["id"]

# ============================================
# TEST 4: Create Task
# ============================================
def test_4_create_task():
    """Test that authenticated user can create a task inside a project"""
    print("\n✅ TEST 4: Creating a new task...")
    
    # First get a token
    client.post("/auth/register", json={
        "name": "Task Creator",
        "email": "task@test.com",
        "password": "test123"
    })
    
    login_response = client.post("/auth/login",
        data={
            "username": "task@test.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]
    
    # First create a project (to put the task in)
    project_response = client.post("/projects/",
        json={"name": "Project for Task"},
        headers={"Authorization": f"Bearer {token}"}
    )
    project_id = project_response.json()["id"]
    
    # Now create a task
    response = client.post("/tasks/",
        json={
            "title": "Complete the API project",
            "description": "Finish all endpoints and deploy",
            "project_id": project_id,
            "status": "pending"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Complete the API project"
    assert data["status"] == "pending"
    assert data["project_id"] == project_id
    
    print("✅ TEST 4 PASSED: Task created successfully!")

# ============================================
# TEST 5: Get Current User
# ============================================
def test_5_get_current_user():
    """Test that authenticated user can get their own profile"""
    print("\n👤 TEST 5: Getting current user info...")
    
    # First register a user
    client.post("/auth/register", json={
        "name": "Profile Checker",
        "email": "profile@test.com",
        "password": "mypassword"
    })
    
    # Login to get token
    login_response = client.post("/auth/login",
        data={
            "username": "profile@test.com",
            "password": "mypassword"
        }
    )
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get("/auth/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "profile@test.com"
    assert data["name"] == "Profile Checker"
    assert "hashed_password" not in data  # Password should NOT be shown!
    
    print("✅ TEST 5 PASSED: Current user info retrieved!")
    print("\n" + "="*50)
    print("🎉 ALL 5 TESTS PASSED! Your API is working correctly! 🎉")
    print("="*50)