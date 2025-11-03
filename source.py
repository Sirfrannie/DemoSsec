from flask import Blueprint, render_template, request, make_response, redirect, url_for, session, current_app
import jwt
import json
import base64
import datetime
import hashlib
import pickle
import os
from functools import wraps

bp = Blueprint('level7', __name__)

# Weak secret for this level
SECRET7 = 'level7_secret_key_2025_LOL_I_KNOW_YOU_WILL_SEE_THIS'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            session['next_url'] = request.url
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

def generate_flag(email):
    """Generate flag using the internal_name from LEVEL_NAMES"""
    level_names = current_app.config.get('LEVEL_NAMES', {})
    prefix, internal_name = level_names.get('level7', ('BINARY_Deserial_RCE', 'binary_deserialization'))
    
    # Hash using internal_name
    data = f"{internal_name}:{email}".encode('utf-8')
    email_hash = hashlib.sha256(data).hexdigest()[:16]
    
    # Return flag with prefix
    return f"FLAG{{{prefix}_{email_hash}}}"

class UserProfile:
    """Safe user profile class"""
    def __init__(self, email, username, role, preferences=None):
        self.email = email
        self.username = username
        self.role = role
        self.preferences = preferences or {}

class CommandExecutor:
    """
    DANGEROUS CLASS - Should never be deserialized from user input!
    This demonstrates RCE via insecure deserialization.
    """
    def __init__(self, command):
        self.command = command
    
    def __reduce__(self):
        # This is called during pickling and can execute arbitrary code!
        import os
        return (os.system, (self.command,))

@bp.route('/')
@login_required
def index():
    """Renders the main page for Level 7."""
    token = request.cookies.get('level7_token')
    user_data = None
    error = None
    payload_type = "standard"
    is_serialized = False
    
    if token:
        try:
            # Decode and verify token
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
                    else:
                        # Dangerous object detected!
                        error = f"⚠️ Dangerous object type detected: {type(user_obj).__name__}"
                        user_data = {
                            'warning': 'Potentially malicious payload detected',
                            'object_type': type(user_obj).__name__
                        }
                        
                except Exception as e:
                    error = f"Deserialization error: {str(e)}"
            else:
                # Standard JWT payload
                user_data = payload
                
        except jwt.ExpiredSignatureError:
            error = "Token has expired. Get a new one."
        except jwt.InvalidSignatureError:
            error = "Invalid signature. Token verification failed."
        except Exception as e:
            error = f"Invalid token: {e}"
    
    return render_template('level7/index.html', 
                           user=user_data, 
                           error=error,
                           payload_type=payload_type,
                           is_serialized=is_serialized,
                           student_email=session['user_email'])

@bp.route('/get-token')
@login_required
def get_token():
    """Generates a new standard token."""
    payload = {
        'email': session['user_email'],
        'username': session['user_name'],
        'role': 'user',
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    
    token = jwt.encode(payload, SECRET7, algorithm='HS256')
    
    resp = make_response(redirect(url_for('level7.index')))
    resp.set_cookie('level7_token', token, httponly=True)
    return resp

@bp.route('/get-serialized-token')
@login_required
def get_serialized_token():
    """Generates a token with serialized UserProfile object."""
    # Create a UserProfile object
    user_obj = UserProfile(
        email=session['user_email'],
        username=session['user_name'],
        role='user',
        preferences={'theme': 'light', 'lang': 'en'}
    )
    
    # Serialize it using pickle
    serialized_bytes = pickle.dumps(user_obj)
    serialized_b64 = base64.b64encode(serialized_bytes).decode('utf-8')
    
    # Create JWT with serialized data
    payload = {
        'serialized_data': serialized_b64,
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    
    token = jwt.encode(payload, SECRET7, algorithm='HS256')
    
    resp = make_response(redirect(url_for('level7.index')))
    resp.set_cookie('level7_token', token, httponly=True)
    return resp

@bp.route('/admin')
@login_required
def admin():
    """
    Admin page that shows the flag.
    Vulnerable to deserialization attack.
    """
    token = request.cookies.get('level7_token')
    flag = None
    error = "No token provided."
    verification_log = []
    payload_info = {}
    
    if token:
        try:
            verification_log.append("📋 Decoding JWT token...")
            payload = jwt.decode(token, SECRET7, algorithms=['HS256'])
            verification_log.append("✅ Token signature verified")
            
            # Check if payload contains serialized data
            if 'serialized_data' in payload:
                verification_log.append("🔍 Serialized data detected in payload")
                payload_info['type'] = 'serialized'
                
                try:
                    serialized_b64 = payload['serialized_data']
                    serialized_bytes = base64.b64decode(serialized_b64)
                    
                    verification_log.append(f"📦 Serialized data size: {len(serialized_bytes)} bytes")
                    verification_log.append("⚠️  Attempting deserialization with pickle.loads()...")
                    
                    # VULNERABLE: Deserialize without validation
                    user_obj = pickle.loads(serialized_bytes)
                    
                    verification_log.append(f"🔓 Deserialization successful: {type(user_obj).__name__}")
                    
                    # Check if it's a UserProfile with admin role
                    if isinstance(user_obj, UserProfile):
                        verification_log.append(f"👤 User object - Role: {user_obj.role}")
                        
                        if user_obj.role == 'admin':
                            verification_log.append("🎉 Admin role confirmed!")
                            flag = generate_flag(session['user_email'])
                        else:
                            error = "Access Denied: Valid UserProfile but role is not 'admin'."
                    else:
                        # Different object type - potential exploit attempt
                        verification_log.append(f"⚠️  Unexpected object type: {type(user_obj).__name__}")
                        error = f"Access Denied: Unexpected object type '{type(user_obj).__name__}'"
                        
                except Exception as e:
                    error = f"Deserialization failed: {str(e)}"
                    verification_log.append(f"❌ Error: {str(e)}")
            else:
                # Standard JWT payload
                verification_log.append("📄 Standard JWT payload (not serialized)")
                payload_info['type'] = 'standard'
                
                if payload.get('role') == 'admin':
                    error = "Access Denied: Standard JWT cannot grant admin access in this level."
                else:
                    error = "Access Denied: This level requires a serialized UserProfile with admin role."
                    
        except jwt.InvalidSignatureError:
            error = "Access Denied: Invalid signature."
            verification_log.append("❌ Invalid signature")
        except Exception as e:
            error = f"Token verification error: {str(e)}"
            verification_log.append(f"❌ Error: {str(e)}")

    return render_template('level7/admin.html', 
                           flag=flag,
                           error=error,
                           verification_log=verification_log,
                           payload_info=payload_info,
                           student_email=session['user_email'])

@bp.route('/help')
@login_required
def help():
    """Help page with exploitation guide."""
    return render_template('level7/help.html',
                           secret=SECRET7,
                           student_email=session['user_email'])

@bp.route('/source')
@login_required
def source():
    """Show vulnerable source code for educational purposes."""
    # Absolute path to this module file
    source_path = os.path.abspath(__file__)

    # Try reading safely with several decoding strategies
    try:
        with open(source_path, 'rb') as f:
            raw = f.read()
        # Try utf-8
        try:
            source_content = raw.decode('utf-8')
        except UnicodeDecodeError as e_utf8:
            # Try latin-1 (will always succeed but preserves bytes)
            try:
                source_content = raw.decode('latin-1')
            except Exception as e_latin:
                # Last resort: decode with replacement to avoid errors
                source_content = raw.decode('utf-8', errors='replace')
                # Add debug info at top so you can see what happened
                source_content = (
                    f"# WARNING: original file had undecodable bytes.\n"
                    f"# utf8_error: {e_utf8}\n"
                    f"# latin1_error: {e_latin}\n\n" + source_content
                )
    except Exception as e_file:
        # Fallback: try to get source from loaded module (works in many run contexts)
        try:
            source_content = inspect.getsource(sys.modules.get(__name__))
        except Exception as e_inspect:
            # Final fallback: informative error for debugging
            source_content = (
                "# Source code not available\n"
                f"# file error: {e_file}\n"
                f"# inspect fallback error: {e_inspect}\n"
                f"# attempted path: {source_path}\n"
            )

    # Optional: log the path so you can verify where it is reading from
    try:
        current_app.logger.debug(f"Serving source file from: {source_path}")
    except Exception:
        pass

    return render_template('level7/source.html',
                           source_code=source_content,
                           student_email=session.get('user_email'))

@bp.route('/exit')
@login_required
def exit_level():
    """Clears the level cookie and redirects to home."""
    resp = make_response(redirect(url_for('home')))
    resp.set_cookie('level7_token', '', expires=0, httponly=True)
    return resp
