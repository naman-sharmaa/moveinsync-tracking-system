"""
Integration Tests for Authentication API
Tests complete authentication flow
"""
import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
class TestAuthenticationAPI:
    """Test authentication endpoints"""
    
    async def test_register_new_user(self):
        """Test user registration"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/register",
                json={
                    "username": "testuser",
                    "email": "test@example.com",
                    "password": "SecurePassword123!",
                    "full_name": "Test User",
                    "phone": "+91-9876543210"
                }
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["username"] == "testuser"
            assert data["email"] == "test@example.com"
            assert "password" not in data  # Should not return password
    
    async def test_register_duplicate_user(self):
        """Test registering duplicate username"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # First registration
            await client.post(
                "/api/auth/register",
                json={
                    "username": "duplicate",
                    "email": "dup1@example.com",
                    "password": "Password123!",
                    "full_name": "Duplicate User 1"
                }
            )
            
            # Duplicate registration
            response = await client.post(
                "/api/auth/register",
                json={
                    "username": "duplicate",
                    "email": "dup2@example.com",
                    "password": "Password123!",
                    "full_name": "Duplicate User 2"
                }
            )
            
            assert response.status_code == 400
            assert "already registered" in response.json()["detail"]
    
    async def test_login_success(self):
        """Test successful login"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register user first
            await client.post(
                "/api/auth/register",
                json={
                    "username": "logintest",
                    "email": "login@example.com",
                    "password": "Password123!",
                    "full_name": "Login Test"
                }
            )
            
            # Login
            response = await client.post(
                "/api/auth/login",
                data={
                    "username": "logintest",
                    "password": "Password123!"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data
            assert "refresh_token" in data
            assert data["token_type"] == "bearer"
    
    async def test_login_wrong_password(self):
        """Test login with wrong password"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register user
            await client.post(
                "/api/auth/register",
                json={
                    "username": "wrongpass",
                    "email": "wrong@example.com",
                    "password": "CorrectPassword123!",
                    "full_name": "Wrong Pass Test"
                }
            )
            
            # Login with wrong password
            response = await client.post(
                "/api/auth/login",
                data={
                    "username": "wrongpass",
                    "password": "WrongPassword123!"
                }
            )
            
            assert response.status_code == 401
            assert "Incorrect" in response.json()["detail"]
    
    async def test_get_current_user(self):
        """Test getting current user info with valid token"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register and login
            await client.post(
                "/api/auth/register",
                json={
                    "username": "currentuser",
                    "email": "current@example.com",
                    "password": "Password123!",
                    "full_name": "Current User"
                }
            )
            
            login_response = await client.post(
                "/api/auth/login",
                data={
                    "username": "currentuser",
                    "password": "Password123!"
                }
            )
            
            token = login_response.json()["access_token"]
            
            # Get current user
            response = await client.get(
                "/api/auth/me",
                headers={"Authorization": f"Bearer {token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["username"] == "currentuser"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
