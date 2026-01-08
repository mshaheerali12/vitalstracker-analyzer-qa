async function loadAnalysis() {
    try {
        const res = await fetch("http://127.0.0.1:8000/analyze", {
            method: "POST"
        });

        const data = await res.json();

        document.getElementById("status").innerText = data.status;
        document.getElementById("risk").innerText = data.risk_level;

        const risksList = document.getElementById("risks");
        risksList.innerHTML = "";
        data.risks.forEach(risk => {
            const li = document.createElement("li");
            li.innerText = risk;
            risksList.appendChild(li);
        });

        const precautionsList = document.getElementById("precautions");
        precautionsList.innerHTML = "";
        data.precautions.forEach(p => {
            const li = document.createElement("li");
            li.innerText = p;
            precautionsList.appendChild(li);
        });

    } catch (err) {
        alert("Failed to load analysis");
    }
}

// ✅ MUST be outside
function goToQA() {
    window.location.href = "/qa";
}

window.onload = loadAnalysis;