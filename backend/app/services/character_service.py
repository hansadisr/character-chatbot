import spacy
from langchain_google_genai import ChatGoogleGenerativeAI
from collections import Counter
import json

# Relative imports
from ..config import settings

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None  # Fallback if model not loaded

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=settings.gemini_api_key,
    temperature=0.7
)

class CharacterService:
    def extract_characters(self, text: str, min_mentions: int = 5) -> list:
        """
        Extract characters using spaCy NER (PDF Listing 17, page 19)
        """
        if nlp is None:
            return []  # No model, no extraction
        doc = nlp(text)
        entities = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
        mention_counts = Counter(entities)
        characters = [
            {"name": name, "mention_count": count}
            for name, count in mention_counts.items() if count >= min_mentions
        ]
        # Add analysis
        for char in characters:
            char.update(self.analyze_personality(text, char["name"]))
            char["character_id"] = f"char_{len(characters):03d}"
            char["first_appearance"] = "Unknown"
            char["description"] = char.get("description", "Key entity")
            char["traits"] = char.get("traits", ["unknown"])
            char["relationships"] = char.get("relationships", [])
        return characters[:10]

    def analyze_personality(self, text: str, name: str) -> dict:
        """
        Analyze traits using Gemini (PDF Section 5.3)
        """
        prompt = f"""
        Analyze '{name}' from text. Extract: description, traits (3-5 list), relationships (2-3 list).
        Concise JSON output.
        Text: {text[:2000]}
        """
        try:
            response = llm.invoke(prompt)
            analysis = json.loads(response.content)
        except:
            analysis = {"description": "Key character", "traits": ["intelligent"], "relationships": []}
        return analysis