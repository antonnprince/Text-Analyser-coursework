import os

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

import services

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # Cloud Run's HTTP/1 request limit


@app.errorhandler(413)
def too_large(_):
    flash("Upload exceeds 32 MiB. Put the files in Cloud Storage and use the bucket option.")
    return redirect(url_for("index"))


@app.get("/")
def index():
    try:
        analyses = services.list_analyses()
    except Exception:
        analyses = []
        flash("Could not reach the analysis service.")
    return render_template("index.html", analyses=analyses)


@app.post("/batches")
def create_batch():
    analyses = request.form.getlist("analyses")
    if not analyses:
        flash("Select at least one analysis.")
        return redirect(url_for("index"))

    try:
        if request.form.get("mode") == "bucket":
            uris = services.list_bucket_files(request.form.get("prefix", "").strip())
        else:
            files = [f for f in request.files.getlist("files") if f.filename]
            uris = services.upload_files(files[: services.MAX_FILES])

        if not uris:
            flash("No .txt files found.")
            return redirect(url_for("index"))

        batch = services.start_batch(uris, analyses)
    except services.RouterError as e:
        flash(str(e))
        return redirect(url_for("index"))

    return redirect(url_for("batch_page", batch_id=batch["batch_id"]))


@app.get("/batches/<batch_id>")
def batch_page(batch_id):
    return render_template("batch.html", batch_id=batch_id)


@app.get("/api/batches/<batch_id>")
def batch_status(batch_id):
    """JSON endpoint polled by the browser."""
    try:
        data = services.get_batch(batch_id, results=request.args.get("results") == "true")
    except services.RouterError as e:
        return jsonify(error=str(e)), 502
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True, port=8080)