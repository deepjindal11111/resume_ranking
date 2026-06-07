def generate_suggestions(skills):
    suggestions = []

    if "python" in skills.lower():
        suggestions.append("Add Flask or Django to strengthen backend profile.")

    if "html" in skills.lower():
        suggestions.append("Consider adding JavaScript for full stack profile.")

    if len(skills.split(",")) < 3:
        suggestions.append("Add more skills to improve ATS score.")

    return suggestions