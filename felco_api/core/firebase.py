import firebase_admin
from firebase_admin import credentials
from felco_api.core.config import FIREBASE_KEY_PATH

cred = credentials.Certificate(FIREBASE_KEY_PATH)
firebase_admin.initialize_app(cred)
