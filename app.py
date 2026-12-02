import os
import uuid
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = os.path.join(
    "static", "uploads"
)

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

ALLOWED_EXTENSIONS = {"mp3"}

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )

@app.route("/", methods=["GET", "POST"])
def index():
    message = None
    audio_url = None
    lyrics = ""

    if request.method == "POST":
        lyrics = request.form.get("lyrics", "").strip()
        audio = request.files.get("audio")

        if not audio or not audio.filename:
            message = "Carica prima una canzone MP3."

        elif not allowed_file(audio.filename):
            message = "Puoi caricare soltanto file MP3."

        elif not lyrics:
            message = "Inserisci il testo da cantare."

        else:
            filename = secure_filename(audio.filename)
            unique_name = str(uuid.uuid4()) + "_" + filename

            path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                unique_name
            )

            audio.save(path)

            audio_url = "/" + path.replace("\\", "/")

            message = (
                "Base caricata e testo ricevuto! "
                "Il motore AI di canto deve ancora "
                "essere collegato."
            )

    return render_template(
        "index.html",
        message=message,
        audio_url=audio_url,
        lyrics=lyrics
    )

@app.errorhandler(413)
def too_large(error):
    return "Il file supera il limite di 30 MB.", 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
