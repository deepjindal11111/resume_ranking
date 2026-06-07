def ats_suggestions(text):

    tips = []

    if "python" not in text.lower():
        tips.append("Add Python skill")

    if "project" not in text.lower():
        tips.append("Mention at least one project")

    if "team" not in text.lower():
        tips.append("Add teamwork experience")

    return tips

def calculate_ats(text):

    score = 0

    keywords = [
        "python",
        "sql",
        "data",
        "analysis",
        "project",
        "team",
        "machine learning",
        "flask",
        "api"
    ]

    for word in keywords:
        if word in text.lower():
            score += 10

    if score > 100:
        score = 100

    return score