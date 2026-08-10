from sentence_transformers import SentenceTransformer
import numpy as np
import nltk


# Download sentence tokenizer data
nltk.download("punkt_tab")


# Load embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def split_into_sentences(text):

    sentences = nltk.sent_tokenize(text)

    return sentences


def create_sentence_embeddings(sentences):

    embeddings = embedding_model.encode(
        sentences,
        normalize_embeddings=True
    )

    return embeddings


def calculate_similarities(embeddings):

    similarities = []

    for i in range(len(embeddings) - 1):

        similarity = np.dot(
            embeddings[i],
            embeddings[i + 1]
        )

        similarities.append(similarity)

    return similarities


def find_breakpoints(similarities, threshold=0.5):

    breakpoints = []

    for i, similarity in enumerate(similarities):

        if similarity < threshold:

            breakpoints.append(i)

    return breakpoints


def create_chunks(sentences, breakpoints):

    chunks = []

    start = 0

    for breakpoint in breakpoints:

        chunk = sentences[start:breakpoint + 1]

        chunks.append(
            " ".join(chunk)
        )

        start = breakpoint + 1


    # Add remaining sentences

    if start < len(sentences):

        chunk = sentences[start:]

        chunks.append(
            " ".join(chunk)
        )


    return chunks


def enforce_max_chunk_size(
    chunks,
    max_words=150
):

    final_chunks = []

    for chunk in chunks:

        words = chunk.split()

        if len(words) <= max_words:

            final_chunks.append(chunk)

            continue


        # Split oversized chunk

        for i in range(
            0,
            len(words),
            max_words
        ):

            smaller_chunk = words[
                i:i + max_words
            ]

            final_chunks.append(
                " ".join(smaller_chunk)
            )


    return final_chunks


def semantic_chunk_text(text):

    # Step 1: sentences

    sentences = split_into_sentences(text)


    # Step 2: embeddings

    embeddings = create_sentence_embeddings(
        sentences
    )


    # Step 3: similarities

    similarities = calculate_similarities(
        embeddings
    )


    # Step 4: semantic breakpoints

    breakpoints = find_breakpoints(
        similarities,
        threshold=0.5
    )


    # Step 5: semantic chunks

    chunks = create_chunks(
        sentences,
        breakpoints
    )


    # Step 6: enforce size limit

    final_chunks = enforce_max_chunk_size(
        chunks,
        max_words=150
    )


    return final_chunks


if __name__ == "__main__":

    transcript = """
    Our backend is written in Python.
    We are using Flask to create the API.
    The Flask server receives audio files.
    Whisper converts the audio into text.

    The frontend is built using JavaScript.
    The browser sends the audio to the backend.
    The transcript is displayed on the webpage.

    The project deadline is Friday.
    The team needs to finish testing before the deadline.
    """

    chunks = semantic_chunk_text(
        transcript
    )


    print("\n===== FINAL CHUNKS =====\n")


    for i, chunk in enumerate(chunks):

        print(f"CHUNK {i + 1}")

        print(chunk)

        print(
            "\nWord count:",
            len(chunk.split())
        )

        print("\n----------------------\n")
