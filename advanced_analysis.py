# advanced_analysis.py - Better symptom analysis
import re
from collections import Counter

class SymptomAnalyzer:
    def __init__(self):
        self.symptom_patterns = {
            "cardiac": [
                r"chest.*pain", r"heart.*pain", r"angina",
                r"radiat.*arm", r"sweat.*chest", r"pressure.*chest"
            ],
            "respiratory": [
                r"breath.*difficult", r"short.*breath", r"wheeze",
                r"cough.*fever", r"chest.*tight", r"cannot.*breathe"
            ],
            "fever": [
                r"fever", r"temperature", r"hot", r"chills",
                r"sweat.*fever", r"body.*ache.*fever"
            ]
        }
    
    def analyze_with_context(self, text, vital_signs):
        """Advanced analysis with context"""
        text_lower = text.lower()
        
        # Score each category
        scores = {}
        for category, patterns in self.symptom_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 1
            scores[category] = score
        
        # Consider vital signs
        if vital_signs.get('temp', 37) > 38.5:
            scores['fever'] += 2
        if vital_signs.get('hr', 80) > 120:
            scores['cardiac'] += 1
        
        # Determine priority
        if scores.get('cardiac', 0) >= 2:
            return "HIGH", "Cardiac symptoms detected"
        elif scores.get('respiratory', 0) >= 2:
            return "HIGH", "Respiratory distress"
        elif sum(scores.values()) >= 3:
            return "MEDIUM", "Multiple symptoms"
        else:
            return "LOW", "Minor symptoms"