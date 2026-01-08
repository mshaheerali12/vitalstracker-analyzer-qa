async function submitVitals() {
    const bp = document.querySelector('input[placeholder="120/80"]').value;
    const glucose = document.querySelector('input[placeholder="90"]').value;
    const heartRate = document.querySelector('input[placeholder="72"]').value;
    const pulse = document.querySelector('input[placeholder="70"]').value;
    const trimesterText = document.querySelector("select").value;
    const details = document.querySelector("textarea").value;

    let trimester = "";
    if (trimesterText.includes("1")) trimester = "1";
    else if (trimesterText.includes("2")) trimester = "2";
    else if (trimesterText.includes("3")) trimester = "3";

    const payload = {
        vitals: {
            blood_pressure: bp,
            glucose_level: Number(glucose),
            heart_rate: Number(heartRate),
            pulse_rate: Number(pulse),
            pregnancy_details: details
        },
        trimester: trimester
    };

    try {
        const res = await fetch("http://127.0.0.1:8000/vitals", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
            
        });

        if (!res.ok) {
            throw new Error("Failed to save vitals");
        }

        const data = await res.json();
        console.log("Vitals Saved:", data);

        // ✅ Correct redirect (FastAPI route)
        window.location.href = "/symptoms";
       

    } catch (err) {
        alert("Error submitting vitals");
        console.error(err);
    }
}
