import numpy as np

from chunker import embedding_model


# --------------------------------------------------
# EMBEDDING MODEL (loaded once in chunker.py)
# --------------------------------------------------


def create_chunk_embeddings(chunks):

    embeddings = embedding_model.encode(
        chunks,
        normalize_embeddings=True
    )

    return embeddings


def create_query_embedding(question):

    embedding = embedding_model.encode(
        question,
        normalize_embeddings=True
    )

    return embedding


def calculate_similarity(
    query_embedding,
    chunk_embeddings
):

    similarities = np.dot(
        chunk_embeddings,
        query_embedding
    )

    return similarities


def retrieve_chunks(
    question,
    chunks,
    chunk_embeddings,
    top_k=3
):

    query_embedding = create_query_embedding(
        question
    )


    similarities = calculate_similarity(
        query_embedding,
        chunk_embeddings
    )


    top_indices = np.argsort(
        similarities
    )[::-1][:top_k]


    results = []


    for index in top_indices:

        results.append({

            "chunk":
                chunks[index],

            "score":
                float(similarities[index])

        })


    return results


if __name__ == "__main__":

    chunks = [

        "The backend uses Flask and Python.",

        "The frontend uses JavaScript and React.",

        "The database is PostgreSQL.",

        "The project deadline is Friday."

    ]


    # Create embeddings

    chunk_embeddings = create_chunk_embeddings(
        chunks
    )


    # Test question

    question = "What database are we using?"


    # Retrieve

    results = retrieve_chunks(

        question,

        chunks,

        chunk_embeddings,

        top_k=5

    )


    print("\n===== RETRIEVAL RESULTS =====")


    for result in results:

        print("\nScore:",
              result["score"])

        print("Chunk:",
              result["chunk"])
