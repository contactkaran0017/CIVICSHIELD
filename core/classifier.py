def suggest_category(text):
    t = (text or "").lower()
    rules = {
        "Road": ["pothole", "road", "crack", "footpath"],
        "Garbage": ["garbage", "waste", "trash", "rubbish", "litter"],
        "Streetlight": ["streetlight", "street light", "lamp", "light pole"],
        "Water": ["leak", "pipe", "no water", "water supply"],
        "Drainage": ["drain", "blocked", "sewage", "flooding"]
    }
    for category, words in rules.items():
        if any(word in t for word in words):
            return category
    return "Other"
