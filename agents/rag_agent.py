from rag.retriever import retrieve

class RAGAgent:
    def run(self, query: str):
        docs = retrieve(query)

        return {
            "type": "rag",
            "documents": docs
        }