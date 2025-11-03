import jwt
import json
import base64
import datetime
import hashlib
import pickle
import os
from levels.level7 import UserProfile

def index():
    """Renders the main page for Level 7."""
    # token = request.cookies.get('level7_token')
    token = ""
    good_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzZXJpYWxpemVkX2RhdGEiOiJnQVNWcWdBQUFBQUFBQUNNRFd4bGRtVnNjeTVzWlhabGJEZVVqQXRWYzJWeVVISnZabWxzWlpTVGxDbUJsSDJVS0l3RlpXMWhhV3lVakJRMk5qQTFNREF6TTBCcmJXbDBiQzVoWXk1MGFKU01DSFZ6WlhKdVlXMWxsSXdZTURBek0wdHBkSFJwYTNWdUlFcGhjbTl2Yld0c2RXVmhsSXdFY205c1paU01CSFZ6WlhLVWpBdHdjbVZtWlhKbGJtTmxjNVI5bENpTUJYUm9aVzFsbEl3RmJHbG5hSFNVakFSc1lXNW5sSXdDWlc2VWRYVmlMZz09IiwiaWF0IjoxNzYyMTAyNDc4LCJleHAiOjE3NjIxODg4Nzh9.BCfvxtx_mDCRVGdYt4Drxmi9Lr5I0P9QTngH4Hbo01c"
    token = good_token

    evil_token ="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzZXJpYWxpemVkX2RhdGEiOiJnQVNWWEFBQUFBQUFBQUNNRFd4bGRtVnNjeTVzWlhabGJEZVVqQXRWYzJWeVVISnZabWxzWlpTVGxDaU1CRzFoYVd5VWpBUnVZVzFsbEl3RllXUnRhVzZVZlpRb2pBVjBhR1Z0WlpTTUJXeHBaMmgwbEl3RWJHRnVaNVNNQW1WdWxIVjBsRktVTGc9PSIsImlhdCI6MTc2MjEwODU5NywiZXhwIjoxNzYyMTk0OTk3fQ.LKAFiE0ERsxdZ6Xc5Y8HH5E9flfnOPxSAdrZi52wOgI"
    token = evil_token

    user_data = None
    error = None
    payload_type = "standard"
    is_serialized = False
    
    # print (f" token: {token}")
    if token:
        try:
            # Decode and verify token
            SECRET7 = 'level7_secret_key_2025_LOL_I_KNOW_YOU_WILL_SEE_THIS'
            payload = jwt.decode(token, SECRET7, algorithms=['HS256'])
            
            # Check if payload contains serialized data
            if 'serialized_data' in payload:
                is_serialized = True
                payload_type = "serialized"
                
                # VULNERABLE: Deserialize user data without validation!
                # In a real attack, this would allow RCE
                try:
                    serialized_b64 = payload['serialized_data']
                    serialized_bytes = base64.b64decode(serialized_b64)
                    
                    # DANGER: pickle.loads() can execute arbitrary code!
                    # We'll limit this for safety but show the concept
                    user_obj = pickle.loads(serialized_bytes)
                    
                    # Check if it's a safe UserProfile object
                    if isinstance(user_obj, UserProfile):
                        user_data = {
                            'email': user_obj.email,
                            'username': user_obj.username,
                            'role': user_obj.role,
                            'preferences': user_obj.preferences,
                            'deserialized': True
                        }
                        print(f"if isinstance(user_obj, UserProfile):\nuser data: {user_data}")
                    else:
                        # Dangerous object detected!
                        error = f"⚠️ Dangerous object type detected: {type(user_obj).__name__}"
                        user_data = {
                            'warning': 'Potentially malicious payload detected',
                            'object_type': type(user_obj).__name__
                        }
                        print(f"else:\n user data: {user_data}")
                        
                        
                except Exception as e:
                    error = f"Deserialization error: {str(e)}"
                    print (error)
            else:
                # Standard JWT payload
                user_data = payload
                print(f"else user data: {user_data}");
                
        except jwt.ExpiredSignatureError:
            error = "Token has expired. Get a new one."
            print (error)
        except jwt.InvalidSignatureError:
            error = "Invalid signature. Token verification failed."
            print (error)
        except Exception as e:
            error = f"Invalid token: {e}"
            print (error)
    
    '''
    return render_template('level7/index.html', 
                           user=user_data, 
                           error=error,
                           payload_type=payload_type,
                           is_serialized=is_serialized,
                           student_email=session['user_email'])
                           '''
if __name__ == "__main__" :
    index();
