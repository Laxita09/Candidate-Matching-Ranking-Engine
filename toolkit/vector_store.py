from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

def build_vectorStore(resumes):
    """
    Build a vector store from resumes text and minimal metadata.
    Only include simple key:value metadata, not nested dicts.
    """

    texts = []
    metadatas = []

    for idx, r in enumerate(resumes):
        texts.append(r.get("text", ""))
        
        meta = {
            "candidate_id": idx + 1,
            "experience": r.get("experience", 0),
            "score": r.get("score", 0.0)
        }
        metadatas.append(meta)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    vectordb = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas
    )

    return vectordb
