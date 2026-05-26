async function translateText() {

    const inputBox = document.getElementById("inputText");
    const text = inputBox.value;

    if (!text || text.trim() === "") {
        alert("Please enter text");
        return;
    }

    try {

        const response = await fetch("/translate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();

        console.log("API RESPONSE:", data);

        // =========================
        // TRANSLATION OUTPUT
        // =========================
        document.getElementById("outputText").innerText =
            data.translated_text || "Translation Failed";

        // =========================
        // LANGUAGE USAGE
        // =========================
        let usageHTML = "";

        if (data.language_percentages) {
            for (let lang in data.language_percentages) {
                usageHTML += `<p>${lang}: ${data.language_percentages[lang]}%</p>`;
            }
        }

        document.getElementById("languageUsage").innerHTML = usageHTML;

        // =========================
        // VECTOR OUTPUT
        // =========================
        let vectorHTML = "";

        if (Array.isArray(data.regional_influence_vector)) {
            data.regional_influence_vector.forEach(item => {
                vectorHTML += `<p>${item[0]} → ${item[1]}</p>`;
            });
        }

        document.getElementById("vectorBox").innerHTML = vectorHTML;

        // =========================
        // SIGNATURE
        // =========================
        document.getElementById("signatureBox").innerText =
            data.dominant_signature || "";

        // =========================
        // SHOW SECTIONS
        // =========================
        document.getElementById("translationSection").style.display = "block";
        document.getElementById("languageSection").style.display = "block";
        document.getElementById("vectorSection").style.display = "block";
        document.getElementById("signatureSection").style.display = "block";

    } catch (error) {
        console.log("ERROR:", error);
        alert("Backend connection failed");
    }
}