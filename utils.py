import os
import fitz  # PyMuPDF for PDF
import re
from difflib import SequenceMatcher

TOPIC_INFO = {
    "Introduction/Definition": {
        "keywords": ["introduction", "definition", "meaning", "overview"],
        "suggestion": "Start with a clear definition or introduction to the topic."
    },
    "Diagram (related to definition)": {
        "keywords": ["diagram", "figure", "illustration"],
        "suggestion": "Include a labeled diagram or figure that supports your explanation."
    },
    "Step-by-step process with an example": {
        "keywords": ["step", "process", "example", "procedure"],
        "suggestion": "Describe the process step by step and give an example."
    },
    "Advantages and disadvantages with justification": {
        "keywords": ["advantage", "disadvantage", "benefit", "limitation", "reason", "justify"],
        "suggestion": "Discuss pros and cons with reasons or justifications."
    },
    "Real-time examples": {
        "keywords": ["real-time", "real world", "practical example"],
        "suggestion": "Provide real-world or practical examples related to the topic."
    },
    "Applications": {
        "keywords": ["application", "use", "utilization", "implementation"],
        "suggestion": "Mention how the topic is used or applied in real life or industry."
    }
}

def extract_text(filepath):
    text = ""
    if filepath.endswith('.pdf'):
        doc = fitz.open(filepath)
        for page in doc:
            text += page.get_text()
    elif filepath.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    return text.lower()

def evaluate_topics(text):
    results = {}
    for topic, data in TOPIC_INFO.items():
        present = any(re.search(r'\b' + re.escape(kw) + r'\b', text) for kw in data["keywords"])
        results[topic] = {
            "present": present,
            "suggestion": None if present else data["suggestion"]
        }
    return results

def check_originality(text, existing_dir='uploads'):
    scores = []
    for filename in os.listdir(existing_dir):
        if filename.endswith(('.pdf', '.txt')):
            other_text = extract_text(os.path.join(existing_dir, filename))
            if other_text and text != other_text:
                ratio = SequenceMatcher(None, text, other_text).ratio()
                scores.append(ratio)
    return round((1 - max(scores)) * 100, 2) if scores else 100.0
