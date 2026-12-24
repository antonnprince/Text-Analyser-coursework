import json
import os
import uuid
from datetime import datetime, timezone

import functions_framework
from flask import jsonify
from google.cloud import firestore, pubsub_v1, storage

BUCKET = os.environ["BUCKET_NAME"]

# Each analysis name is also the name of its Pub/Sub topic
ANALYSES = ["sentence-length", "sentence-start-words", "word-frequency"]

db = firestore.Client(database="metadata")
PROJECT_ID = db.project
gcs = storage.Client()
publisher = pubsub_v1.PublisherClient()


@functions_framework.http
def main_router(request):
    path = request.path.rstrip("/")

    # show available functions
    if request.method == "GET" and path == "/analyses":
        return jsonify(available=ANALYSES), 200

    # GET /jobs/<job_id> -> check status and results
    if request.method == "GET" and path.startswith("/jobs/"):
        job_id = path.split("/")[-1]
        job_ref = db.collection("jobs").document(job_id)
        doc = job_ref.get()
        if not doc.exists:
            return jsonify(error="Job not found"), 404
        data = doc.to_dict()
        data["results"] = {r.id: r.to_dict() for r in job_ref.collection("results").stream()}
        return jsonify(data), 200

    if request.method != "POST":
        return jsonify(error="Method not allowed"), 405

    # POST -> file + list of analyses
    file = request.files.get("file")
    if file is None:
        return jsonify(error="Missing 'file' upload."), 400

    try:
        analyses = json.loads(request.form.get("analyses", "[]"))
    except json.JSONDecodeError:
        return jsonify(error="'analyses' must be a JSON list."), 400

    if not isinstance(analyses, list) or not analyses:
        return jsonify(error="Select at least one analysis.", available=ANALYSES), 400

    unknown = [a for a in analyses if a not in ANALYSES]
    if unknown:
        return jsonify(error=f"Unknown analyses: {unknown}", available=ANALYSES), 400

    # 1. Save the file in Cloud Storage
    job_id = uuid.uuid4().hex
    blob_path = f"uploads/{job_id}/{file.filename}"
    gcs.bucket(BUCKET).blob(blob_path).upload_from_file(
        file.stream, content_type=file.content_type
    )
    dataset_uri = f"gs://{BUCKET}/{blob_path}"

    # 2. Save the job in Firestore
    db.collection("jobs").document(job_id).set({
        "dataset_uri": dataset_uri,
        "requested": analyses,
        "status": {a: "pending" for a in analyses},
        "created_at": datetime.now(timezone.utc),
    })

    # 3. Publish one event per selected analysis
    message = json.dumps({"job_id": job_id, "dataset_uri": dataset_uri}).encode("utf-8")
    for name in analyses:
        topic_path = publisher.topic_path(PROJECT_ID, name)
        publisher.publish(topic_path, message).result()

    return jsonify(job_id=job_id, requested=analyses, status="accepted"), 202