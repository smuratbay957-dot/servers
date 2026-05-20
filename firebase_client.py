import firebase_admin
from firebase_admin import credentials, firestore

_db = None

def init_firebase():
    global _db
    try:
        cred = credentials.Certificate("service_account.json")
        app = firebase_admin.initialize_app(cred, {"projectId": "zxmax-com"})
        _db = firestore.client()
        return True
    except Exception as e:
        print(f"[FIREBASE] Xatolik: {e}")
        return False

def get_db():
    global _db
    if _db is None:
        ok = init_firebase()
        if not ok:
            return None
    return _db

def get_user_by_username(username):
    db = get_db()
    if not db:
        return None
    docs = db.collection("users").where("username", "==", username).limit(1).get()
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        return data
    return None

def update_user_coins(uid, amount):
    db = get_db()
    if not db:
        return False
    try:
        db.collection("users").document(uid).update({
            "coins": firestore.firestore.FieldValue.increment(amount),
            "totalEarned": firestore.firestore.FieldValue.increment(amount),
        })
        return True
    except:
        return False
