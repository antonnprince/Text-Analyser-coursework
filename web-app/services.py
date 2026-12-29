import os
import uuid
from concurrent.futures import ThreadPoolExecutor

import requests
from google.cloud import storage
from werkzeug.utils import secure_filename

ROUTER_URL = os.environ["ROUTER_URL"].rstrip("/")
BUCKET = os.environ["BUCKET_NAME"].strip()
MAX_FILES = 200

gcs = storage.Client()


class RouterError(Exception):
    pass


def _error(response):
    try:
        return response.json().get("error", response.text)
    except ValueError:
        return f"Analysis service returned HTTP {response.status_code}"


def list_analyses():
    r = requests.get(f"{ROUTER_URL}/analyses", timeout=10)
    r.raise_for_status()
    return r.json()["available"]


def upload_files(files):
    """Upload the browser's files to Cloud Storage in parallel; return gs:// URIs."""
    upload_id = uuid.uuid4().hex
    bucket = gcs.bucket(BUCKET)

    def upload(item):
        index, f = item
        name = secure_filename(f.filename) or "file.txt"
        path = f"uploads/{upload_id}/{index:04d}/{name}"
        bucket.blob(path).upload_from_file(f.stream, content_type=f.content_type)
        return f"gs://{BUCKET}/{path}"

    with ThreadPoolExecutor(max_workers=16) as pool:
        return list(pool.map(upload, enumerate(files)))


def list_bucket_files(prefix):
    """Batch mode: .txt files already in the bucket under a prefix."""
    blobs = gcs.list_blobs(BUCKET, prefix=prefix)
    uris = [f"gs://{BUCKET}/{b.name}" for b in blobs if b.name.lower().endswith(".txt")]
    return uris[:MAX_FILES]


def start_batch(uris, analyses):
    r = requests.post(
        f"{ROUTER_URL}/batches",
        json={"files": uris, "analyses": analyses},
        timeout=60,
    )
    if not r.ok:
        raise RouterError(_error(r))
    return r.json()


def get_batch(batch_id, results=False):
    r = requests.get(
        f"{ROUTER_URL}/batches/{batch_id}",
        params={"results": str(results).lower()},
        timeout=30,
    )
    if not r.ok:
        raise RouterError(_error(r))
    return r.json()