import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
DB_PORT = int(os.getenv('DB_PORT', '3306'))
DB_NAME = os.getenv('DB_NAME', 'morphia_db')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')

# Bootstrap administrator: used only if the database has no Admin account yet.
ADMIN_NAME = os.getenv('MORPHIA_ADMIN_NAME', 'MORPHIA Administrator')
ADMIN_NIM = os.getenv('MORPHIA_ADMIN_NIM', 'MORPHIA-ADMIN')
ADMIN_USERNAME = os.getenv('MORPHIA_ADMIN_USERNAME', 'admin')
ADMIN_EMAIL = os.getenv('MORPHIA_ADMIN_EMAIL', 'admin@morphia.local')
ADMIN_PASSWORD = os.getenv('MORPHIA_ADMIN_PASSWORD', 'MorphiaAdmin!2026')
