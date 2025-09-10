import os
import json
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timezone
from dotenv import load_dotenv
import firebase_admin
from firebase_admin import credentials, firestore

from crew.manager import CrewManager
from crew.analyzer_agent import AnalyzerAgent
import threading
# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

# -----------------------------
# Initialize Flask app
# -----------------------------
app = Flask(__name__)
CORS(app)

# -----------------------------
# Initialize Firebase
# -----------------------------
try:
    service_account_info = json.loads(os.getenv("FIREBASE_SERVICE_ACCOUNT"))
    cred = credentials.Certificate(service_account_info)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("✅ Firebase initialized successfully.")
except Exception as e:
    print("❌ Firebase initialization failed:", e)
    db = None

# -----------------------------
# POST: Create new proposal
# -----------------------------


@app.route("/api/proposals", methods=["POST"])
def create_proposal():
    if db is None:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.get_json()
    proposal_name = data.get("proposal_name")
    owner_name = data.get("owner_name", "vTechOwner")
    status = data.get("status", "In Progress")
    type_val = data.get("type", "Fed")
    content = data.get("content", [])
    last_updated = datetime.now(timezone.utc)

    if not proposal_name:
        return jsonify({"error": "proposal_name is required"}), 400

    try:
        # Save proposal in Firestore
        doc_ref = db.collection("proposals").add({
            "name": proposal_name,
            "user": owner_name,
            "status": status,
            "type": type_val,
            "content": content,
            "lastUpdated": last_updated
        })

        # Return response immediately
        response = {
            "id": doc_ref[1].id,
            "name": proposal_name,
            "user": owner_name,
            "status": status,
            "type": type_val,
            "content": content,
            "lastUpdated": last_updated.isoformat()
        }

        # Start analyzer agent in a separate thread
        def run_analyzer():
            analyzer = AnalyzerAgent()
            analyzer.process_content(content, proposal_id=doc_ref[1].id)

        threading.Thread(target=run_analyzer).start()

        return jsonify(response), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# GET: Fetch all proposals
# -----------------------------
@app.route("/api/proposals", methods=["GET"])
def get_proposals():
    if db is None:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        docs = db.collection("proposals") \
                 .order_by("lastUpdated", direction=firestore.Query.DESCENDING) \
                 .stream()
        proposals = []
        for doc in docs:
            d = doc.to_dict()
            proposals.append({
                "id": doc.id,
                "name": d.get("name"),
                "user": d.get("user"),
                "status": d.get("status"),
                "type": d.get("type"),
                "lastUpdated": d.get("lastUpdated").strftime("%Y-%m-%d %H:%M:%S") if d.get("lastUpdated") else None,
                "content": d.get("content", [])
            })
        return jsonify(proposals), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------------
# GET: Fetch single proposal by ID
# -----------------------------
@app.route("/api/proposals/<proposal_id>", methods=["GET"])
def get_proposal(proposal_id):
    if db is None:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        doc_ref = db.collection("proposals").document(proposal_id)
        doc = doc_ref.get()
        if not doc.exists:
            return jsonify({"error": "Proposal not found"}), 404

        d = doc.to_dict()
        proposal = {
            "id": doc.id,
            "name": d.get("name"),
            "user": d.get("user"),
            "status": d.get("status"),
            "type": d.get("type"),
            "lastUpdated": d.get("lastUpdated").strftime("%Y-%m-%d %H:%M:%S") if d.get("lastUpdated") else None,
            "content": d.get("content", [])
        }
        return jsonify(proposal), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------------
# PUT: Update a proposal by ID
# -----------------------------
@app.route("/api/proposals/<proposal_id>", methods=["PUT"])
def update_proposal(proposal_id):
    if db is None:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.get_json()
    try:
        doc_ref = db.collection("proposals").document(proposal_id)
        doc = doc_ref.get()

        if not doc.exists:
            return jsonify({"error": "Proposal not found"}), 404

        update_data = {
            "name": data.get("proposal_name", doc.to_dict().get("name")),
            "user": data.get("owner_name", doc.to_dict().get("user")),
            "status": data.get("status", doc.to_dict().get("status")),
            "type": data.get("type", doc.to_dict().get("type")),
            "content": data.get("content", doc.to_dict().get("content")),
            "lastUpdated": datetime.now(timezone.utc)
        }
        doc_ref.update(update_data)

        return jsonify({"message": f"Proposal {proposal_id} updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------------
# DELETE: Delete a proposal by ID
# -----------------------------
@app.route("/api/proposals/<proposal_id>", methods=["DELETE"])
def delete_proposal(proposal_id):
    if db is None:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        doc_ref = db.collection("proposals").document(proposal_id)
        doc = doc_ref.get()

        if not doc.exists:
            return jsonify({"error": "Proposal not found"}), 404

        doc_ref.delete()
        return jsonify({"message": f"Proposal {proposal_id} deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------------
# Main entry
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
