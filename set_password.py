import getpass
import json
import os
import secrets
from werkzeug.security import generate_password_hash

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "secret.json")
password = input("New password (typing stays hidden): ")
if len(password) < 12:
    raise SystemExit("Use at least 12 characters.")
if password != input("Type it again: "):
    raise SystemExit("They don't match.")
with open(path, "w") as file:
    json.dump({"password": generate_password_hash(password), "key": secrets.token_hex(32)}, file)
os.chmod(path, 0o600)
print("Password saved.")
