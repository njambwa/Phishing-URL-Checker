const scanButton = document.getElementById("scanButton");
const urlInput = document.getElementById("urlInput");
const errorMessage = document.getElementById("errorMessage");
const results = document.getElementById("results");

scanButton.addEventListener("click", scanUrl);
urlInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") scanUrl();
});

async function scanUrl() {
  const url = urlInput.value.trim();
  errorMessage.textContent = "";
  results.classList.add("hidden");

  if (!url) {
    errorMessage.textContent = "Please enter a URL first.";
    return;
  }

  scanButton.disabled = true;
  scanButton.textContent = "Scanning...";

  try {
    const response = await fetch("/api/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    });

    const data = await response.json();

    if (!data.valid) {
      errorMessage.textContent = data.error;
      return;
    }

    showResults(data);
  } catch (error) {
    errorMessage.textContent = "Could not contact the scanner. Is the Flask server running?";
  } finally {
    scanButton.disabled = false;
    scanButton.textContent = "Scan URL";
  }
}

function showResults(data) {
  results.classList.remove("hidden");
  results.dataset.risk = data.risk;

  document.getElementById("riskLabel").textContent = `${data.risk} risk`;
  document.getElementById("scoreValue").textContent = data.score;
  document.getElementById("meterFill").style.width = `${data.score}%`;
  document.getElementById("summary").textContent = data.summary;

  const list = document.getElementById("findingsList");
  list.replaceChildren();

  if (data.findings.length === 0) {
    const item = document.createElement("li");
    item.textContent = "No warning signs were found by the current rules.";
    list.appendChild(item);
  } else {
    data.findings.forEach((finding) => {
      const item = document.createElement("li");
      item.textContent = `${finding.message} (+${finding.points} points)`;
      list.appendChild(item);
    });
  }
}
