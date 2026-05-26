from flask import Flask, render_template, request, jsonify
import re
import requests

app = Flask(__name__)

# =========================
# TELUGU WORD LIST (for analysis)
# =========================
TELUGU_WORDS = {
    "nenu", "nuvvu", "meeru", "memu", "mana", "vadu", "aame", "vaallu",
    "emi", "enti", "evaru", "ekkada", "ikkade", "akkade", "ela", "enduku",
    "chala", "bagundi", "bagunnanu", "ledu", "undi", "unnadu", "unnaanu",
    "velutunnanu", "vastunnanu", "chestunnanu", "ante", "ani", "kani",
    "kadu", "ayindi", "avutundi", "chesadu", "chesindi", "vaddu", "sari",
    "naaku", "niku", "maaku", "meeku", "okka", "rendu", "moodu",
    "intiki", "cinema", "tindi", "neeru", "nilabadi", "povu",
    "raa", "ra", "leka", "aithe", "kaadu", "marchipoyanu", "telugu",
    "anduke", "ikkada", "adhi", "idi", "adi", "manishi", "illu", "oorlo",
    "vellanu", "vellaanu", "vellaadu", "vellindi", "vellam",
    "chesanu", "vaadu", "vallu", "ku", "ki", "lo", "tho"
}

# =========================
# ROMANIZED → TELUGU SCRIPT MAP
# =========================
ROMANIZED_TO_SCRIPT = {
    "nenu": "నేను", "nuvvu": "నువ్వు", "meeru": "మీరు",
    "memu": "మేము", "mana": "మన", "vadu": "వాడు", "vaadu": "వాడు",
    "aame": "ఆమె", "vallu": "వాళ్ళు", "vaallu": "వాళ్ళు",
    "ki": "కి", "lo": "లో", "tho": "తో", "ku": "కు",
    "vellanu": "వెళ్ళను", "vellaanu": "వెళ్ళాను",
    "vellaadu": "వెళ్ళాడు", "vellindi": "వెళ్ళింది",
    "vellam": "వెళ్ళాం", "velutunnanu": "వెళ్తున్నాను",
    "vastunnanu": "వస్తున్నాను", "chestunnanu": "చేస్తున్నాను",
    "chesanu": "చేశాను", "chesadu": "చేశాడు", "chesindi": "చేసింది",
    "bagundi": "బాగుంది", "bagunnanu": "బాగున్నాను",
    "ledu": "లేదు", "undi": "ఉంది", "unnadu": "ఉన్నాడు",
    "unnaanu": "ఉన్నాను", "emi": "ఏమి", "enti": "ఏంటి",
    "evaru": "ఎవరు", "ekkada": "ఎక్కడ", "ikkade": "ఇక్కడే",
    "akkade": "అక్కడే", "ela": "ఎలా", "enduku": "ఎందుకు",
    "chala": "చాలా", "ante": "అంటే", "ani": "అని",
    "kani": "కానీ", "kadu": "కాదు", "kaadu": "కాదు",
    "ayindi": "అయింది", "avutundi": "అవుతుంది",
    "vaddu": "వద్దు", "sari": "సరి",
    "naaku": "నాకు", "niku": "నీకు", "maaku": "మాకు", "meeku": "మీకు",
    "marchipoyanu": "మర్చిపోయాను", "intiki": "ఇంటికి",
    "tindi": "తిండి", "neeru": "నీరు", "illu": "ఇల్లు",
    "manishi": "మనిషి", "aithe": "అయితే", "adhi": "అది",
    "idi": "ఇది", "anduke": "అందుకే", "povu": "పోవు",
    "raa": "రా", "ra": "రా", "leka": "లేక",
    "okka": "ఒక్క", "rendu": "రెండు", "moodu": "మూడు",
    "oorlo": "ఊర్లో", "college": "కాలేజ్",
    "school": "స్కూల్", "office": "ఆఫీస్",
    "unnavu":   "ఉన్నావు",   # are you (informal)
"unnaru":   "ఉన్నారు",   # are you (formal)
"vachanu":  "వచ్చాను",   # I came
"vachadu":  "వచ్చాడు",   # he came
"vachindi": "వచ్చింది",  # she/it came
"tinnanu":  "తిన్నాను",  # I ate
"tinnadu":  "తిన్నాడు",  # he ate
"chudanu":  "చూడను",     # I won't see
"chusanu":  "చూశాను",    # I saw
"chusadu":  "చూశాడు",    # he saw
"podamu":   "పోదాము",    # let's go
"vaddamu":  "వద్దాము",   # let's not
"istanu":   "ఇస్తాను",   # I will give
"teesanu":  "తీశాను",    # I took
"padukunnanu": "పడుకుంటున్నాను",  # I am sleeping
"tirugutunnanu": "తిరుగుతున్నాను", # I am roaming
"unnanu":  "ఉన్నాను",   # I am  (short spelling)
"unnaanu": "ఉన్నాను",   # I am  (long spelling)
}

# =========================
# CLEAN TEXT
# =========================
def preprocess_text(text):
    return re.sub(r'\s+', ' ', text).strip()

# =========================
# ROMANIZED → SCRIPT CONVERTER
# =========================
def convert_to_script(text):
    words = text.split()
    result = []
    for word in words:
        clean = re.sub(r'[^a-zA-Z]', '', word.lower())
        if clean in ROMANIZED_TO_SCRIPT:
            result.append(ROMANIZED_TO_SCRIPT[clean])
        else:
            result.append(word)
    converted = " ".join(result)
    print("CONVERTED:", converted)
    return converted

# =========================
# LANGUAGE ANALYSIS
# =========================
def analyze_language(text):
    words = re.findall(r'\b\w+\b', text.lower())
    if not words:
        return {}, [], "Unknown"

    telugu_count  = sum(1 for w in words if w in TELUGU_WORDS)
    english_count = len(words) - telugu_count
    total         = len(words)

    telugu_pct  = round((telugu_count / total) * 100)
    english_pct = 100 - telugu_pct

    language_percentages = {
        "Telugu (Romanized)": telugu_pct,
        "English":            english_pct
    }

    regional_influence_vector = [
        ["Telugu Influence",  f"{telugu_pct}%"],
        ["English Influence", f"{english_pct}%"],
        ["Code-Mix Ratio",    f"{telugu_count}T : {english_count}E"]
    ]

    if telugu_pct >= 70:
        signature = "High Telugu — Native Speaker Pattern"
    elif telugu_pct >= 40:
        signature = "Balanced Code-Mix — Telugu-English Bilingual"
    elif telugu_pct >= 10:
        signature = "English Dominant — Telugu Influence Detected"
    else:
        signature = "English Only — No Telugu Detected"

    return language_percentages, regional_influence_vector, signature

# =========================
# TRANSLATION (GOOGLE FREE ENDPOINT)
# =========================
def translate_text(text):
    try:
        # Step 1: convert Romanized Telugu words → Telugu script
        converted = convert_to_script(text)

        # Step 2: send converted text to Google Translate
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl":     "te",   # Telugu source — works now that script is real Telugu
            "tl":     "en",
            "dt":     "t",
            "q":      converted
        }

        headers = {"User-Agent": "Mozilla/5.0"}

        res  = requests.get(url, params=params, headers=headers, timeout=10)
        data = res.json()

        translated = ""
        for chunk in data[0]:
            if chunk[0]:
                translated += chunk[0]

        translated = translated.strip()

        if not translated:
            return None

        return translated

    except Exception as e:
        print("Translation Error:", e)
        return None

# =========================
# ROUTES
# =========================
@app.route('/')
def home():
    return render_template("index.html")


@app.route('/translate', methods=['POST'])
def translate():
    body = request.get_json()

    if not body or not body.get("text", "").strip():
        return jsonify({"error": "No text provided"}), 400

    user_text = preprocess_text(body.get("text", ""))
    print("INPUT:", user_text)

    language_percentages, regional_influence_vector, dominant_signature = analyze_language(user_text)

    translated = translate_text(user_text)

    if translated is None:
        translated = "Translation failed. Please try again."

    print("OUTPUT:", translated)

    return jsonify({
        "translated_text":           translated,
        "language_percentages":      language_percentages,
        "regional_influence_vector": regional_influence_vector,
        "dominant_signature":        dominant_signature
    })


if __name__ == "__main__":
    app.run(debug=True)