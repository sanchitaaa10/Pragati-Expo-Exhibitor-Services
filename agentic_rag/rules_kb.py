"""TF-IDF search over static Pragati Expo exhibitor rules."""

from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


RULES_DOCS: List[Tuple[str, str]] = [
    (
        "Power Load & Electrical Rules",
        "Each 9 sqm shell-scheme stall includes a 1 kW single-phase power connection and one 5A socket. "
        "Extra power load costs Rs. 3,500 per kW and must be booked 7 days before setup. "
        "Three-phase heavy machinery power requires an ELCB safety breaker.",
    ),
    (
        "Stall Height & Fascia Rules",
        "Standard shell-scheme stall height is 2.5 meters. Bare-space custom stalls can go up to 4.0 meters "
        "(6.0 meters in Hall 5 with structural approval). No drilling or nailing is allowed on hall pillars.",
    ),
    (
        "Exhibitor Badges & Passes",
        "Every 9 sqm stall receives 4 free exhibitor badges. Extra exhibitor badges cost Rs. 500 each. "
        "Badges are mandatory inside Halls 1 to 6 and can be collected from Gate 4 Registration Desk.",
    ),
    (
        "Logistics, Trucks & Setup Timings",
        "Truck entry is allowed through Gate 7 only from 6:00 AM to 10:00 PM during build-up days. "
        "Forklift service is free up to 2 tons if booked 48 hours ahead; late bookings cost Rs. 1,200/hour. "
        "Dismantling begins only after 6:00 PM on the final day.",
    ),
    (
        "Fire Safety & Wi-Fi",
        "Every stall over 18 sqm must keep one 2 kg ABC fire extinguisher. Cooking or open flames are banned inside halls. "
        "Free exhibitor Wi-Fi (Pragati_Expo_5G) supports 4 devices per stall; dedicated LAN costs Rs. 4,000.",
    ),
]


class RulesKnowledgeBase:
    """Simple TF-IDF retriever over static Pragati Expo PDF rules."""

    def __init__(self, docs: List[Tuple[str, str]] = RULES_DOCS):
        self.docs = docs
        self.texts = [f"{title}: {body}" for title, body in docs]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.texts)

    def search(self, query: str, top_k: int = 2, min_score: float = 0.08) -> List[dict]:
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix).flatten()
        ranked = scores.argsort()[::-1][:top_k]
        results = []
        for idx in ranked:
            score = float(scores[idx])
            if score >= min_score:
                title, body = self.docs[idx]
                results.append({"title": title, "text": body, "score": round(score, 3)})
        return results
