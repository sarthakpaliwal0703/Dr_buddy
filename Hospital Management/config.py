import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-super-secret-key-change-me')
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:root@localhost:5432/dr_buddy'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FLASK_ENV = 'development'