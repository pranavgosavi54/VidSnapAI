
from flask import Flask, render_template, request
import uuid
import os
from werkzeug.utils import secure_filename

# --------------------------------
# PROJECT CONFIGURATION
# --------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "user_uploads")
REEL_FOLDER = os.path.join(BASE_DIR, "static", "reels")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

# Create required folders
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REEL_FOLDER, exist_ok=True)


# --------------------------------
# CHECK ALLOWED FILES
# --------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------
# CREATE REEL / UPLOAD IMAGES
# --------------------------------

@app.route("/create", methods=["GET", "POST"])
def create():

    if request.method == "POST":

        rec_id = request.form.get("uuid")
        desc = request.form.get("text", "")

        # Validate upload ID
        try:
            rec_id = str(uuid.UUID(rec_id))
        except (ValueError, TypeError, AttributeError):
            return "Invalid upload ID. Please reload the page.", 400

        # Create user folder
        folder_path = os.path.join(UPLOAD_FOLDER, rec_id)
        os.makedirs(folder_path, exist_ok=True)

        input_files = []

        # Save uploaded images
        for file in request.files.values():

            if not file or not file.filename:
                continue

            filename = secure_filename(file.filename)

            if not filename or not allowed_file(filename):
                continue

            extension = filename.rsplit(".", 1)[1].lower()

            # Generate unique filename
            unique_filename = f"{uuid.uuid4().hex}.{extension}"

            file_path = os.path.join(folder_path, unique_filename)

            file.save(file_path)

            input_files.append(file_path)

            print("Saved image:", file_path)

        # Check uploaded images
        if not input_files:
            return "Please upload at least one valid image.", 400

        # Save description
        desc_path = os.path.join(folder_path, "desc.txt")

        with open(desc_path, "w", encoding="utf-8") as f:
            f.write(desc)

        # Create FFmpeg input.txt
        input_txt = os.path.join(folder_path, "input.txt")

        with open(input_txt, "w", encoding="utf-8") as f:

            for image_path in input_files:

                safe_path = os.path.abspath(image_path).replace("\\", "/")
                safe_path = safe_path.replace("'", "\\'")

                f.write(f"file '{safe_path}'\n")
                f.write("duration 1\n")

            # Repeat last image
            last_image = os.path.abspath(input_files[-1]).replace("\\", "/")
            last_image = last_image.replace("'", "\\'")

            f.write(f"file '{last_image}'\n")

        print("Created:", input_txt)
        print("Upload completed successfully!")

        return render_template("create.html", myid=rec_id)

    # Generate new ID for upload page
    myid = str(uuid.uuid4())

    return render_template("create.html", myid=myid)


# --------------------------------
# GALLERY
# --------------------------------

@app.route("/gallery")
def gallery():

    os.makedirs(REEL_FOLDER, exist_ok=True)

    reels = [
        filename
        for filename in os.listdir(REEL_FOLDER)
        if filename.lower().endswith(".mp4")
    ]

    print("Available reels:", reels)

    return render_template("gallery.html", reels=reels)


# --------------------------------
# RUN FLASK
# --------------------------------

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
