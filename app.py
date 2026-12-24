import  os
import tempfile
from pathlib import Path
from flask import Flask, jsonify, request, send_file

from database.db import (
    init_db,
    create_complaint,
    list_complaints,
    get_by_reference,
    update_status,
    dashboard_counts,
    export_csv,
)
from core.classifier import suggest_category
from core.engine import CivicEngine

STATUSES = ["New", "Under Review", "In Progress", "Resolved", "Rejected"]
CATEGORIES = ["Road", "Garbage", "Streetlight", "Water", "Drainage", "Other"]

app = Flask(__name__)
init_db()
engine = CivicEngine()
@app.route('/')
def home():
    return jsonify({"status": "running", "service": "CVICSHIELD"})
@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "engine_loaded": getattr(engine, "loaded", True),
    })


@app.post("/api/suggest-category")
def api_suggest_category():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    suggestion = suggest_category(f"{title} {description}".strip())
    if suggestion not in CATEGORIES:
        suggestion = "Other"
    return jsonify({"category": suggestion})


@app.post("/api/complaints")
def api_create_complaint():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    category = (data.get("category") or "Other").strip()
    location = (data.get("location") or "").strip()

    if not title or not description:
        return jsonify({"error": "title and description are required"}), 400
    if category not in CATEGORIES:
        category = "Other"

    existing = list_complaints(status="All")
    duplicate_of = None
    best_score = 0.0

    for item in existing:
        existing_text = f"{item.get('title', '')} {item.get('description', '')}"
        score = engine.similarity(f"{title} {description}", existing_text)
        if score > best_score:
            best_score = score
        if score >= 35 and duplicate_of is None:
            duplicate_of = item.get("reference_id")

    priority_score = engine.score_priority(category, f"{title} {description}")
    complaint = create_complaint(
        title=title,
        description=description,
        category=category,
        location=location,
        priority_score=priority_score,
        duplicate_of=duplicate_of,
    )
    return jsonify({
        "complaint": complaint,
        "duplicate_of": duplicate_of,
        "similarity_score": best_score,
    }), 201


@app.get("/api/complaints")
def api_list_complaints():
    status = request.args.get("status", "All")
    items = list_complaints(status=status)
    items.sort(key=lambda x: x.get("priority_score", 0), reverse=True)
    return jsonify({"complaints": items})


@app.get("/api/complaints/<reference_id>")
def api_get_complaint(reference_id):
    item = get_by_reference(reference_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"complaint": item})


@app.patch("/api/complaints/<int:complaint_id>/status")
def api_update_status(complaint_id):
    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip()
    if new_status not in STATUSES:
        return jsonify({"error": "Invalid status"}), 400
    updated = update_status(complaint_id, new_status)
    if not updated:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"complaint": updated})


@app.get("/api/dashboard")
def api_dashboard():
    return jsonify(dashboard_counts())


@app.get("/api/export")
def api_export():
    tmp_path = Path(tempfile.gettempdir()) / "civicshield_complaints.csv"
    export_csv(str(tmp_path))
    return send_file(tmp_path, as_attachment=True, download_name="complaints.csv")


if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get('port',5000)), debug=True)
