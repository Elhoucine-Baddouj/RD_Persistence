// ==========================================
// Tab Management
// ==========================================
function switchTab(tabName) {
    // Hide all panels
    document.querySelectorAll(".tab-panel").forEach(panel => {
        panel.classList.remove("active");
    });

    // Show selected panel
    const panel = document.getElementById(tabName);
    if (panel) {
        panel.classList.add("active");
    }

    // Update buttons
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.classList.remove("active");
    });
    const btn = document.querySelector(`[data-tab="${tabName}"]`);
    if (btn) {
        btn.classList.add("active");
    }

    // Load tab-specific data
    if (tabName === "listeners") {
        loadListenersUI();
    }
}

// ==========================================
// Listener Form Management
// ==========================================
function showListenerForm() {
    const container = document.getElementById("listener-form-container");
    if (container) {
        container.style.display = "block";
        document.getElementById("listener-name").focus();
    }
}

function hideListenerForm() {
    const container = document.getElementById("listener-form-container");
    if (container) {
        container.style.display = "none";
        document.getElementById("listener-form").reset();
    }
}

async function submitListenerForm(e) {
    e.preventDefault();

    const config = {
        name: document.getElementById("listener-name").value,
        protocol: document.getElementById("listener-protocol").value,
        host: document.getElementById("listener-host").value,
        port: parseInt(document.getElementById("listener-port").value),
        beacon_interval: parseInt(document.getElementById("listener-interval").value || 5),
        user_agent: document.getElementById("listener-ua").value || undefined
    };

    try {
        const res = await fetch(`${API}/listeners`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(config)
        });

        if (!res.ok) {
            const error = await res.json();
            addConsoleLog(`[-] Error: ${error.detail}`, "error");
            return;
        }

        const listener = await res.json();
        addConsoleLog(`[+] Listener created: ${listener.listener_id}`, "success");
        addConsoleLog(`[+] Endpoint: ${config.protocol}://${config.host}:${config.port}`, "info");
        
        hideListenerForm();
        loadListenersUI();
    } catch (error) {
        addConsoleLog(`[-] Failed to create listener: ${error.message}`, "error");
    }
}

// ==========================================
// Load Listeners UI
// ==========================================
async function loadListenersUI() {
    try {
        const res = await fetch(`${API}/listeners`);
        const listeners = await res.json();

        const tbody = document.getElementById("listeners-tbody");
        tbody.innerHTML = "";

        if (!Array.isArray(listeners) || listeners.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align: center; padding: 20px; color: #999;">No listeners configured. Create one to start!</td></tr>';
            return;
        }

        listeners.forEach(listener => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td><strong>${listener.name}</strong></td>
                <td>${listener.protocol}</td>
                <td><code>${listener.protocol.toLowerCase()}://${listener.host}:${listener.port}</code></td>
                <td><span class="status-${listener.enabled ? 'active' : 'inactive'}">${listener.enabled ? '🟢 Active' : '🔴 Inactive'}</span></td>
                <td><span class="info">${listener.agents_connected || 0}</span></td>
                <td>${listener.beacon_interval || 5}s</td>
                <td><small>${new Date(listener.created_at).toLocaleString()}</small></td>
                <td>
                    <div class="button-group">
                        ${listener.enabled ? 
                            `<button class="btn-primary btn-small" onclick="stopListenerUI('${listener.listener_id}')">Stop</button>` :
                            `<button class="btn-success btn-small" onclick="startListenerUI('${listener.listener_id}')">Start</button>`
                        }
                        <button class="btn-secondary btn-small" onclick="viewListenerStats('${listener.listener_id}')">Stats</button>
                        <button class="btn-danger btn-small" onclick="deleteListenerUI('${listener.listener_id}')">Delete</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });

        addConsoleLog(`[+] Loaded ${listeners.length} listeners`, "success");
    } catch (error) {
        addConsoleLog(`[-] Failed to load listeners: ${error.message}`, "error");
        const tbody = document.getElementById("listeners-tbody");
        tbody.innerHTML = '<tr><td colspan="8" style="color: red;">Error loading listeners</td></tr>';
    }
}

// ==========================================
// Listener Actions
// ==========================================
async function startListenerUI(listenerId) {
    try {
        await fetch(`${API}/listeners/${listenerId}/start`, { method: "POST" });
        addConsoleLog(`[+] Listener started`, "success");
        loadListenersUI();
    } catch (e) {
        addConsoleLog(`[-] Error: ${e.message}`, "error");
    }
}

async function stopListenerUI(listenerId) {
    try {
        await fetch(`${API}/listeners/${listenerId}/stop`, { method: "POST" });
        addConsoleLog(`[+] Listener stopped`, "success");
        loadListenersUI();
    } catch (e) {
        addConsoleLog(`[-] Error: ${e.message}`, "error");
    }
}

async function deleteListenerUI(listenerId) {
    if (!confirm("Delete this listener? All associated agents will be removed.")) return;

    try {
        await fetch(`${API}/listeners/${listenerId}`, { method: "DELETE" });
        addConsoleLog(`[+] Listener deleted`, "success");
        loadListenersUI();
    } catch (e) {
        addConsoleLog(`[-] Error: ${e.message}`, "error");
    }
}

async function viewListenerStats(listenerId) {
    try {
        const res = await fetch(`${API}/listeners/${listenerId}/stats`);
        const stats = await res.json();

        addConsoleLog(`\n[*] === Listener Stats ===`, "info");
        addConsoleLog(`    Name: ${stats.name}`, "info");
        addConsoleLog(`    Endpoint: ${stats.endpoint}`, "info");
        addConsoleLog(`    Total Agents: ${stats.total_agents}`, "info");
        addConsoleLog(`    Alive Agents: ${stats.alive_agents}`, "success");
        addConsoleLog(`    Created: ${new Date(stats.created_at).toLocaleString()}`, "info");
        addConsoleLog(``, "info");
    } catch (e) {
        addConsoleLog(`[-] Error: ${e.message}`, "error");
    }
}

// ==========================================
// Initialize on page load
// ==========================================
document.addEventListener("DOMContentLoaded", () => {
    // First tab is active by default
    switchTab("sessions");
});
