import json
import os
import hashlib
from typing import Tuple

class Auth:
    def __init__(self):
        self.accounts_file = "accounts.json"
        self._ensure_accounts_file_exists()
    
    def _ensure_accounts_file_exists(self):
        if not os.path.exists(self.accounts_file):
            with open(self.accounts_file, 'w') as f:
                json.dump({}, f)
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register(self, username: str, password: str) -> Tuple[bool, str]:
        """Register a new user. Returns (success, message)"""
        try:
            with open(self.accounts_file, 'r') as f:
                accounts = json.load(f)
            
            if username in accounts:
                return False, "Username already exists"
            
            accounts[username] = {
                "password": self._hash_password(password)
            }
            
            with open(self.accounts_file, 'w') as f:
                json.dump(accounts, f, indent=4)
            
            return True, "Registration successful"
            
        except Exception as e:
            return False, f"Registration failed: {str(e)}"
    
    def login(self, username: str, password: str) -> Tuple[bool, str]:
        """Login a user. Returns (success, message)"""
        try:
            with open(self.accounts_file, 'r') as f:
                accounts = json.load(f)
            
            if username not in accounts:
                return False, "Username not found"
            
            if accounts[username]["password"] != self._hash_password(password):
                return False, "Incorrect password"
            
            return True, "Login successful"
            
        except Exception as e:
            return False, f"Login failed: {str(e)}" 