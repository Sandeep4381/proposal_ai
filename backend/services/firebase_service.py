import os
import json
import firebase_admin
from firebase_admin import credentials, firestore

class FirebaseService:
    def __init__(self):
        try:
            service_account_info = json.loads(os.getenv("FIREBASE_SERVICE_ACCOUNT"))
            cred = credentials.Certificate(service_account_info)
            firebase_admin.initialize_app(cred)
            self.db = firestore.client()
            print("✅ Firebase initialized")
        except Exception as e:
            print("❌ Firebase init failed:", e)
            self.db = None

    def add_proposal(self, proposal_data: dict):
        if not self.db:
            return None
        doc_ref = self.db.collection("proposals").add(proposal_data)
        return doc_ref[1].id

    def get_proposals(self):
        if not self.db:
            return []
        docs = self.db.collection("proposals").order_by("lastUpdated", direction=firestore.Query.DESCENDING).stream()
        return [{**d.to_dict(), "id": d.id} for d in docs]
