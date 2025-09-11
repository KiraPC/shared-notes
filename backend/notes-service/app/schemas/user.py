"""
User schemas for Notes Service
"""

class CurrentUser:
    """Represents the current authenticated user from JWT token"""
    
    def __init__(self, user_id: int, username: str, email: str):
        self.id = user_id
        self.username = username
        self.email = email
    
    def __repr__(self):
        return f"<CurrentUser(id={self.id}, username='{self.username}')>"
    
    def __str__(self):
        return f"{self.username} (ID: {self.id})"
