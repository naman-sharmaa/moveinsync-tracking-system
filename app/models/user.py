"""
User Model
Implements user authentication and authorization.

OOP Principles:
- Encapsulation: User data and methods in one class
- Data validation through ORM

Complexity:
- Space: O(1) per user
- Queries: O(log n) with proper indexing
"""
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class UserRole(enum.Enum):
    """User role enumeration for role-based access control"""
    ADMIN = "admin"
    DRIVER = "driver"
    OPERATOR = "operator"
    EMPLOYEE = "employee"


class User(Base):
    """
    User Model
    
    Represents system users with authentication credentials
    
    Indexes:
    - email: O(log n) lookup
    - username: O(log n) lookup
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    role = Column(Enum(UserRole), default=UserRole.EMPLOYEE, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    # If user is a driver, they will have associated trips
    # trips = relationship("Trip", back_populates="driver", foreign_keys="Trip.driver_id")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role.value}')>"
    
    def to_dict(self):
        """Convert user to dictionary (excluding sensitive data)"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "role": self.role.value,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
