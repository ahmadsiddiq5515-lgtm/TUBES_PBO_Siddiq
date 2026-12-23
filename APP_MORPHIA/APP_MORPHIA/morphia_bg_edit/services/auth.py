import re
from argon2 import PasswordHasher
from database.db import query, insert
ph=PasswordHasher()

def register(name,nim,username,email,password,role='Member'):
    name=name.strip(); nim=nim.strip(); username=username.strip(); email=email.strip().lower()
    if not all([name,nim,username,email,password]): raise ValueError('Semua kolom wajib diisi.')
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$',email): raise ValueError('Format email tidak valid.')
    if len(password)<8: raise ValueError('Password minimal 8 karakter.')
    if query('SELECT id FROM users WHERE nim=:n OR username=:u OR email=:e',{'n':nim,'u':username,'e':email}): raise ValueError('NIM, username, atau email sudah digunakan.')
    rid=query('SELECT id FROM roles WHERE name=:r',{'r':role})
    if not rid: raise ValueError('Role tidak tersedia.')
    uid=insert('INSERT INTO users(role_id,full_name,nim,username,email,password_hash) VALUES(:r,:n,:i,:u,:e,:p)',{'r':rid[0]['id'],'n':name,'i':nim,'u':username,'e':email,'p':ph.hash(password)})
    insert('INSERT INTO user_profiles(user_id) VALUES(:u)',{'u':uid})
    insert('INSERT INTO user_settings(user_id) VALUES(:u)',{'u':uid})
    return uid

def login(identifier,password):
    rows=query('SELECT u.*,r.name role_name FROM users u JOIN roles r ON r.id=u.role_id WHERE u.email=:x OR u.username=:x LIMIT 1',{'x':identifier.strip()})
    if not rows: raise ValueError('Akun tidak ditemukan.')
    user=rows[0]
    if not user['is_active']: raise ValueError('Akun dinonaktifkan.')
    try: ph.verify(user['password_hash'],password)
    except Exception: raise ValueError('Password tidak sesuai.')
    return user


def ensure_default_admin():
    """Create one local bootstrap administrator only when no Admin account exists."""
    admins=query("SELECT u.id FROM users AS u JOIN roles AS r ON r.id=u.role_id WHERE r.name='Admin' LIMIT 1")
    if admins:
        return False
    from config import ADMIN_NAME, ADMIN_NIM, ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD
    role=query("SELECT id FROM roles WHERE name='Admin' LIMIT 1")
    if not role:
        raise RuntimeError("Admin role is missing. Re-import database/morphia_schema.sql.")
    uid=insert(
        "INSERT INTO users(role_id,full_name,nim,username,email,password_hash) "
        "VALUES(:r,:n,:i,:u,:e,:p)",
        {'r':role[0]['id'],'n':ADMIN_NAME,'i':ADMIN_NIM,'u':ADMIN_USERNAME,
         'e':ADMIN_EMAIL,'p':ph.hash(ADMIN_PASSWORD)}
    )
    insert("INSERT INTO user_profiles(user_id) VALUES(:u)",{'u':uid})
    insert("INSERT INTO user_settings(user_id) VALUES(:u)",{'u':uid})
    return True
