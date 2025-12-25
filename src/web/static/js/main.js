let userAborted = false;

function showError(message) {
    logTerminal(message, "red");
}

function updateProgress(percent) {
    document.getElementById("progressBar").style.width = percent + "%";
    logTerminal(`Progress: ${percent}%`, "cyan");
}

function logTerminal(message, cssClass = "green") {
    const terminal = document.getElementById("terminal");
    const line = document.createElement("div");
    line.className = "terminal-line " + cssClass;
    line.textContent = "[*] " + message;
    terminal.appendChild(line);
    terminal.scrollTop = terminal.scrollHeight;
}

function clearTerminal() {
    document.getElementById("terminal").innerHTML = "";
}

function startScan() {
    userAborted = false;
    const ip = document.getElementById("ip").value;
    const start = document.getElementById("start").value;
    const end = document.getElementById("end").value;
    const mode = document.getElementById("mode").value;

    const startBtn = document.getElementById("scanBtn");
    const stopBtn = document.getElementById("stopBtn");

    // -------- Frontend Validation --------
    if (!ip) {
        showError("Target IP is missing.");
        return;
    }

    if (!start || !end) {
        showError("Start port and end port must be provided.");
        return;
    }

    if (isNaN(start) || isNaN(end)) {
        showError("Port values must be numeric.");
        return;
    }

    if (parseInt(start) < 1 || parseInt(end) < 1) {
        showError("Port numbers must be greater than 0.");
        return;
    }

    if (parseInt(start) > parseInt(end)) {
        showError("Start port cannot be greater than end port.");
        return;
    }

    if (parseInt(end) > 65535) {
        showError("Port number cannot exceed 65535.");
        return;
    }

    // -------- UI Setup --------
    clearTerminal();
    updateProgress(0);

    startBtn.disabled = true;
    stopBtn.disabled = false;

    logTerminal("Scanning in progress...", "yellow");
    logTerminal(`Target: ${ip}`);
    logTerminal(`Port range: ${start} → ${end}`);

    if (mode === "benchmark") {
        logTerminal("Benchmark mode selected", "yellow");
        logTerminal("Phase 1/2: Sequential scan started", "cyan");
    } else {
        logTerminal(`Starting ${mode.toUpperCase()} scan...`, "cyan");
    }

    // -------- Fetch Request --------
    fetch("/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            target_ip: ip,
            start_port: start,
            end_port: end,
            mode: mode
        })
    })
    .then(res => {
        if (!res.ok) {
            return res.json().then(err => { throw err; });
        }
        return res.json();
    })
    .then(data => {
        if (userAborted) {
            logTerminal("Backend response ignored due to user abort.", "yellow");
            return;
        }
        if (data.aborted) {
            logTerminal("Scan aborted by user. No results saved.", "red");
            updateProgress(0);

            if (data.cpu_cores) {
                logTerminal(`CPU Cores Detected: ${data.cpu_cores}`, "yellow");
            }
            return;
        }

        // -------- Benchmark Output --------
        if (data.mode === "benchmark") {
            updateProgress(50);
            logTerminal("Sequential scan completed.", "yellow");
            logTerminal(`Sequential time: ${data.sequential_time} seconds`);

            logTerminal("Phase 2/2: Parallel scan started", "cyan");

            updateProgress(100);
            logTerminal("Parallel scan completed.", "yellow");
            logTerminal(`Parallel time: ${data.parallel_time} seconds`);

            logTerminal(`CPU Cores Used: ${data.cpu_cores}`, "cyan");
            logTerminal(`Observed Speedup: ${data.speedup}×`, "green");
            logTerminal(`Amdahl's Law Speedup: ${data.amdahl_speedup}×`, "yellow");

            logTerminal(`CSV saved: ${data.csv_file}`, "cyan");
            logTerminal(`Graph saved: ${data.graph_file}`, "cyan");
            return;
        }

        // -------- Normal Scan Output --------
        updateProgress(100);
        logTerminal("Scan completed successfully.", "yellow");
        logTerminal(`Open ports: ${data.open_ports.join(", ") || "None"}`);
        logTerminal(`Time taken: ${data.time_taken} seconds`);
    })
    .catch(err => {
        if (err && err.message) {
            logTerminal("Error: " + err.message, "red");
        } else {
            logTerminal("Unexpected error occurred.", "red");
        }
    })
    .finally(() => {
        if (!userAborted) {
            logTerminal("Scanner idle.", "cyan");
        }
        
        logTerminal("Scanner idle.", "cyan");
        startBtn.disabled = false;
        stopBtn.disabled = true;
    });
}

function stopScan() {
    userAborted = true;

    fetch("/stop", { method: "POST" });

    logTerminal("Scan aborted by user. Discarding results...", "red");
    updateProgress(0);

    document.getElementById("scanBtn").disabled = false;
    document.getElementById("stopBtn").disabled = true;
}
