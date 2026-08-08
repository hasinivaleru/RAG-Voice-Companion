from flask import Flask, request, jsonify
from flask_cors import CORS

from faster_whisper import WhisperModel

import os


# --------------------------------------------------
# CREATE FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)

CORS(app)


# --------------------------------------------------
# UPLOAD FOLDER
# --------------------------------------------------

UPLOAD_FOLDER = "../uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --------------------------------------------------
# LOAD WHISPER MODEL
# --------------------------------------------------

print("Loading Whisper model...")

model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("Whisper model loaded successfully!")


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    return "Voice RAG Companion backend is running!"


# --------------------------------------------------
# UPLOAD AND TRANSCRIBE AUDIO
# --------------------------------------------------

@app.route("/upload", methods=["POST"])
def upload_audio():

    try:

        # Check whether an audio file was sent

        if "audio" not in request.files:

            return jsonify({
                "error": "No audio file received."
            }), 400


        # Get the audio file

        audio_file = request.files["audio"]


        # Check whether a file was actually selected

        if audio_file.filename == "":

            return jsonify({
                "error": "No file selected."
            }), 400


        # Create the path where the audio will be saved

        file_path = os.path.join(
            UPLOAD_FOLDER,
            audio_file.filename
        )


        # Save the audio file

        audio_file.save(file_path)


        print("Audio received:", audio_file.filename)

        print("Starting transcription...")


        # --------------------------------------------------
        # WHISPER TRANSCRIPTION
        # --------------------------------------------------

        segments, info = model.transcribe(
            file_path
        )


        # Store the text here

        transcript = ""


        # Go through every piece of the transcription

        for segment in segments:

            transcript += segment.text + " "


        # Remove unnecessary spaces

        transcript = transcript.strip()


        print("Transcription completed!")


        print("Transcript:")

        print(transcript)


        # --------------------------------------------------
        # SEND TRANSCRIPT BACK TO WEBSITE
        # --------------------------------------------------

        return jsonify({

            "message": "Audio transcribed successfully!",

            "filename": audio_file.filename,

            "transcript": transcript

        })


    except Exception as e:

        print("ERROR:", str(e))


        return jsonify({

            "error": str(e)

        }), 500


# --------------------------------------------------
# START FLASK SERVER
# --------------------------------------------------

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )