# utils/ats_score.py

def calculate_ats(text):
    
    score = 0

    # Important keywords for ATS
    keywords = [
        "python",
        "sql",
        "data",
        "analysis",
        "machine learning",
        "flask",
        "api",
        "project",
        "team",
        "communication"
    ]

    # Check keywords in resume text
    for word in keywords:
        if word in text.lower():
            score += 10

    # Maximum score limit
    if score > 100:
        score = 100

    return score