import re, math, pickle
from collections import Counter, defaultdict
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="QuickBite Support API")
saved = pickle.load(open("models/ticket_model.pkl", "rb"))
class_counts = saved["class_counts"]
word_counts = {k: Counter(v) for k, v in saved["word_counts"].items()}
vocab = set()
for c in word_counts.values():
    vocab.update(c)
totals = {c: sum(word_counts[c].values()) for c in class_counts}
total_docs = sum(class_counts.values())

def tokens(t):
    return re.findall(r"[a-z]+", t.lower())

def predict(text):
    best, best_score = None, -1e18
    for c in class_counts:
        score = math.log(class_counts[c] / total_docs)
        for w in tokens(text):
            score += math.log((word_counts[c][w] + 1) / (totals[c] + len(vocab)))
        if score > best_score:
            best, best_score = c, score
    return best

policy = open("data/raw/policies.md", encoding="utf-8").read()
chunks = [c.strip() for c in policy.split("\n\n") if len(c.strip()) > 40]

def search(query):
    q = set(tokens(query))
    return max(chunks, key=lambda c: len(q & set(tokens(c))))

class Ticket(BaseModel):
    text: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict_ticket(ticket: Ticket):
    return {"category": predict(ticket.text)}

@app.post("/ask")
def ask(ticket: Ticket):
    return {"answer": search(ticket.text)}