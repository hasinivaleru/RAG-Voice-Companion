from flask import Flask, request, jsonify
from flask_cors import CORS

from faster_whisper import WhisperModel

from chunker import semantic_chunk_text

from retriever import (
    create_chunk_embeddings,
    retrieve_chunks
)

from llm import generate_answer

import os


# --------------------------------------------------
# CREATE FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)

CORS(app)


# --------------------------------------------------
# IN-MEMORY STORE FOR CHUNKS AND EMBEDDINGS
# --------------------------------------------------

chunks = []

chunk_embeddings = None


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

        global chunks
        global chunk_embeddings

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
        # SEMANTIC CHUNKING
        # --------------------------------------------------

        chunks = semantic_chunk_text(transcript)

        chunk_embeddings = create_chunk_embeddings(chunks)


        print("Chunks created:", len(chunks))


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
# ASK A QUESTION (RETRIEVAL)
# --------------------------------------------------

@app.route("/ask", methods=["POST"])
def ask_question():

    try:

        global chunks
        global chunk_embeddings

        data = request.get_json()

        question = data.get("question")


        if not question:

            return jsonify({
                "error": "No question provided."
            }), 400


        if not chunks or chunk_embeddings is None:

            return jsonify({
                "error": "No transcript has been uploaded yet."
            }), 400


        results = retrieve_chunks(

            question,

            chunks,

            chunk_embeddings,

            top_k=3

        )


        # -----------------------------------------
        # GENERATION
        # -----------------------------------------

        answer = generate_answer(

            question,

            results

        )


        return jsonify({

            "question": question,

            "answer": answer,

            "results": results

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