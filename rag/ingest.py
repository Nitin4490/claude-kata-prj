import os

def load_docs():
    docs = []
    for file in os.listdir("docs"):
        with open(f"docs/{file}", "r") as f:
            docs.append(f.read())
    return docs