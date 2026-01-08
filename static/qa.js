const riskLevelEl = document.getElementById("riskLevel");
const precautionsList = document.getElementById("precautionsList");
const answerText = document.getElementById("answerText");

// Load context from backend (already stored in GLOBAL_STATE)
fetch("http://127.0.0.1:8000/analyze")
    .then(res => res.json())
    .then(data => {
        riskLevelEl.textContent = data.risk_level;

        precautionsList.innerHTML = "";
        data.precautions.forEach(p => {
            const li = document.createElement("li");
            li.textContent = p;
            precautionsList.appendChild(li);
        });
    });

async function askQuestion() {
    const question = document.getElementById("question").value.trim();
    if (!question) {
        alert("Please enter a question");
        return;
    }

    answerText.textContent = "Thinking...";

    const res = await fetch(" http://127.0.0.1:8000/qa", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
    });

    const data = await res.json();
    answerText.textContent = data.answer;
}