const API = `${window.location.origin}/api`;
let currentAgent = null;
let cachedAgents = [];
let cachedListeners = [];
let cachedListenerProfiles = [];
let selectedListenerId = null;
let selectedAgentId = null;
let activeCmdkIndex = 0;
let eventsWidth = 330;
let bottomHeight = 180;
const EVENTS_WIDTH_KEY = "lab_events_width";
const BOTTOM_HEIGHT_KEY = "lab_bottom_height";
const CMDK_ACTIONS = [
    { id: "chat", label: "Switch: Lab Console", run: () => switchBottomTab("chat") },
    { id: "loot", label: "Switch: Detection Notes", run: () => switchBottomTab("loot") },
    { id: "listeners", label: "Switch: Listener Lab", run: () => switchBottomTab("listeners") },
    { id: "new-listener", label: "Listener: New", run: () => openListenerModal("create") },
    { id: "refresh", label: "Refresh all", run: () => refreshAll() }
];

document.addEventListener("DOMContentLoaded", () => {
    setupEvents();
    setupSortableTables();
    initEventResizer();
    initBottomResizer();
    tickClock();
    setInterval(tickClock, 1000);
    refreshAll();
    setInterval(refreshAll, 3000);
    addConsoleLog("[*] Defensive Listener Lab UI started (Ctrl+K for palette)", "info");
});

function setupEvents() {
    const input = document.getElementById("console-input");
    const runBtn = document.getElementById("execute-btn");
    const filter = document.getElementById("agent-filter");
    const modal = document.getElementById("agent-modal");
    const newListenerBtn = document.getElementById("new-listener-btn");
    const listenerModal = document.getElementById("listener-modal");
    const tabChat = document.getElementById("tab-chat");
    const tabLoot = document.getElementById("tab-loot");
    const tabListeners = document.getElementById("tab-listeners");
    const listenerAddBtn = document.getElementById("listener-add-btn");
    const listenerRemoveBtn = document.getElementById("listener-remove-btn");
    const listenerEditBtn = document.getElementById("listener-edit-btn");
    const listenerStartBtn = document.getElementById("listener-start-btn");
    const listenerStopBtn = document.getElementById("listener-stop-btn");
    const listenerStatsBtn = document.getElementById("listener-stats-btn");
    const listenerExportBtn = document.getElementById("listener-export-btn");
    const cmdkInput = document.getElementById("cmdk-input");

    if (runBtn) runBtn.addEventListener("click", executeConsoleCommand);
    if (input) input.addEventListener("keydown", (e) => {
        if (e.key === "Enter") executeConsoleCommand();
    });
    if (filter) filter.addEventListener("input", filterAgentsTable);

    if (newListenerBtn) newListenerBtn.addEventListener("click", () => openListenerModal("create"));
    if (tabChat) tabChat.addEventListener("click", () => switchBottomTab("chat"));
    if (tabLoot) tabLoot.addEventListener("click", () => switchBottomTab("loot"));
    if (tabListeners) tabListeners.addEventListener("click", () => switchBottomTab("listeners"));

    if (listenerAddBtn) listenerAddBtn.addEventListener("click", () => openListenerModal("create"));
    if (listenerEditBtn) listenerEditBtn.addEventListener("click", () => openListenerModal("edit"));
    if (listenerRemoveBtn) listenerRemoveBtn.addEventListener("click", removeSelectedListener);
    if (listenerStartBtn) listenerStartBtn.addEventListener("click", startSelectedListener);
    if (listenerStopBtn) listenerStopBtn.addEventListener("click", stopSelectedListener);
    if (listenerStatsBtn) listenerStatsBtn.addEventListener("click", showSelectedListenerStats);
    if (listenerExportBtn) listenerExportBtn.addEventListener("click", exportSelectedListener);

    if (modal) modal.addEventListener("click", (e) => {
        if (e.target.id === "agent-modal") closeModal();
    });
    if (listenerModal) listenerModal.addEventListener("click", (e) => {
        if (e.target.id === "listener-modal") closeListenerModal();
    });

    document.addEventListener("keydown", (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
            e.preventDefault();
            openCmdk();
        }
        if (e.key === "Escape") {
            closeCmdk();
        }
    });
    if (cmdkInput) {
        cmdkInput.addEventListener("input", renderCmdkList);
        cmdkInput.addEventListener("keydown", onCmdkKeydown);
    }
}

function initEventResizer() {
    const workspace = document.querySelector(".workspace");
    const resizer = document.getElementById("events-resizer");
    if (!workspace || !resizer) return;

    const savedWidth = parseInt(localStorage.getItem(EVENTS_WIDTH_KEY) || "330", 10);
    if (!Number.isNaN(savedWidth)) eventsWidth = Math.min(Math.max(savedWidth, 240), 700);
    applyEventsLayout();

    let dragging = false;
    const onMouseMove = (e) => {
        if (!dragging) return;
        const rect = workspace.getBoundingClientRect();
        const next = rect.right - e.clientX;
        eventsWidth = Math.min(Math.max(Math.round(next), 240), 700);
        applyEventsLayout();
    };
    const onMouseUp = () => {
        if (!dragging) return;
        dragging = false;
        document.body.style.cursor = "";
        localStorage.setItem(EVENTS_WIDTH_KEY, String(eventsWidth));
    };

    resizer.addEventListener("mousedown", (e) => {
        e.preventDefault();
        dragging = true;
        document.body.style.cursor = "col-resize";
    });
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
}

function applyEventsLayout() {
    const workspace = document.querySelector(".workspace");
    if (!workspace) return;

    if (window.innerWidth <= 1200) {
        workspace.style.gridTemplateColumns = "";
        return;
    }

    workspace.style.gridTemplateColumns = `1fr 14px ${eventsWidth}px`;
}

function initBottomResizer() {
    const app = document.querySelector(".lab-app");
    const resizer = document.getElementById("bottom-resizer");
    if (!app || !resizer) return;

    const savedHeight = parseInt(localStorage.getItem(BOTTOM_HEIGHT_KEY) || "180", 10);
    if (!Number.isNaN(savedHeight)) bottomHeight = Math.min(Math.max(savedHeight, 120), 420);
    applyBottomLayout();

    let dragging = false;
    const onMouseMove = (e) => {
        if (!dragging) return;
        const rect = app.getBoundingClientRect();
        const next = rect.bottom - e.clientY;
        bottomHeight = Math.min(Math.max(Math.round(next), 120), 420);
        applyBottomLayout();
    };
    const onMouseUp = () => {
        if (!dragging) return;
        dragging = false;
        document.body.style.cursor = "";
        localStorage.setItem(BOTTOM_HEIGHT_KEY, String(bottomHeight));
    };

    resizer.addEventListener("mousedown", (e) => {
        e.preventDefault();
        dragging = true;
        document.body.style.cursor = "row-resize";
    });
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
    window.addEventListener("resize", applyBottomLayout);
}

function applyBottomLayout() {
    const app = document.querySelector(".lab-app");
    if (!app) return;
    app.style.gridTemplateRows = `38px 1fr 12px ${bottomHeight}px`;
}

async function refreshAll() {
    await loadDashboardStats();
    await loadAgents();
    await loadListenerProfiles();
    await loadListeners();
    loadEventsFromAgents();
    renderListenersTable();
}

function switchBottomTab(tab) {
    const chatView = document.getElementById("chat-view");
    const lootView = document.getElementById("loot-view");
    const listenersView = document.getElementById("listeners-view");
    const tabChat = document.getElementById("tab-chat");
    const tabLoot = document.getElementById("tab-loot");
    const tabListeners = document.getElementById("tab-listeners");

    // reset views
    if (chatView) chatView.classList.remove("active");
    if (lootView) lootView.classList.remove("active");
    if (listenersView) listenersView.classList.remove("active");
    if (tabChat) tabChat.classList.remove("active");
    if (tabLoot) tabLoot.classList.remove("active");
    if (tabListeners) tabListeners.classList.remove("active");

    if (tab === "listeners") {
        if (listenersView) listenersView.classList.add("active");
        if (tabListeners) tabListeners.classList.add("active");
        renderListenersTable();
        return;
    }

    if (tab === "loot") {
        if (lootView) lootView.classList.add("active");
        if (tabLoot) tabLoot.classList.add("active");
        return;
    }

    if (chatView) chatView.classList.add("active");
    if (tabChat) tabChat.classList.add("active");
}

function tickClock() {
    document.getElementById("header-time").textContent = new Date().toLocaleTimeString("en-US", { hour12: false });
}

async function loadDashboardStats() {
    try {
        const res = await fetch(`${API}/health`);
        const data = await res.json();
        const ok = data.status === "healthy" || data.status === "online" || data.status === "operational";
        const statusEl = document.getElementById("server-status");
        statusEl.className = `status-indicator ${ok ? "online" : "offline"}`;
        statusEl.textContent = ok ? "ONLINE" : "OFFLINE";
    } catch (e) {
        const statusEl = document.getElementById("server-status");
        statusEl.className = "status-indicator offline";
        statusEl.textContent = "OFFLINE";
    }
}

function addConsoleLog(message, type = "info") {
    const output = document.getElementById("console-output");
    const line = document.createElement("div");
    line.className = `console-line ${type}`;
    line.textContent = message;
    output.appendChild(line);
    output.scrollTop = output.scrollHeight;
    const lines = output.querySelectorAll(".console-line");
    if (lines.length > 600) lines[0].remove();
}

function toast(message, type = "info") {
    const box = document.getElementById("toast-container");
    if (!box) return;
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    box.appendChild(el);
    setTimeout(() => el.remove(), 2600);
}

function executeConsoleCommand() {
    const input = document.getElementById("console-input");
    const cmd = input.value.trim();
    if (!cmd) return;
    input.value = "";
    addConsoleLog(`> ${cmd}`, "info");

    if (cmd === "help") addConsoleLog("[*] commands: help, agents, listeners, clear, health", "info");
    else if (cmd === "agents") addConsoleLog(`[+] sessions: ${cachedAgents.length}`, "success");
    else if (cmd === "listeners") addConsoleLog(`[+] listeners: ${cachedListeners.length}`, "success");
    else if (cmd === "health") loadDashboardStats();
    else if (cmd === "clear") document.getElementById("console-output").innerHTML = "";
    else addConsoleLog(`[-] unknown command: ${cmd}`, "error");
}

async function loadAgents() {
    try {
        const res = await fetch(`${API}/agents/`);
        const agents = await res.json();
        cachedAgents = Array.isArray(agents) ? agents : [];

        const tbody = document.getElementById("agents-tbody");
        tbody.innerHTML = "";
        if (!cachedAgents.length) {
            tbody.innerHTML = '<tr class="loading"><td colspan="10">No simulated agents</td></tr>';
            return;
        }

        cachedAgents.forEach((agent) => {
            const tr = document.createElement("tr");
            tr.className = "agent-row";
            if (selectedAgentId && agent.agent_id === selectedAgentId) {
                tr.classList.add("selected");
            }
            tr.addEventListener("click", () => {
                selectedAgentId = agent.agent_id;
                renderAgentsSelection();
                showAgentDetails(agent.agent_id);
            });
            const aliveClass = agent.status || "sleeping";
            const osText = (agent.operating_system || "unknown").toString();
            const osLower = osText.toLowerCase();
            const osClass = osLower.includes("win") ? "os-windows" : (osLower.includes("linux") ? "os-linux" : "os-other");
            const healthText = aliveClass === "alive" ? "responsive" : (aliveClass === "dead" ? "offline" : "sleeping");
            tr.innerHTML = `
                <td>${agent.agent_id?.slice(0, 8) ?? "-"}</td>
                <td>${agent.ip_address ?? "-"}</td>
                <td>${agent.system_info?.ip ?? "-"}</td>
                <td>${agent.username ?? "-"}</td>
                <td>${agent.hostname ?? "-"}</td>
                <td><span class="agent-badge ${osClass}">${osText}</span></td>
                <td>lab-simulator</td>
                <td>${agent.process_id ?? "-"}</td>
                <td>${formatTimeAgo(agent.last_seen)}</td>
                <td><span class="status-cell ${aliveClass}"></span><span class="health-text">${healthText}</span></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        addConsoleLog(`[-] agents fetch failed: ${e.message}`, "error");
    }
}

function renderAgentsSelection() {
    document.querySelectorAll(".agent-row").forEach((row) => {
        const idCell = row.querySelector("td");
        const rowId = idCell ? idCell.textContent.trim() : "";
        row.classList.toggle("selected", selectedAgentId && rowId === selectedAgentId.slice(0, 8));
    });
}

function filterAgentsTable() {
    const q = document.getElementById("agent-filter").value.toLowerCase();
    document.querySelectorAll(".agent-row").forEach((row) => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? "" : "none";
    });
}

function formatTimeAgo(ts) {
    const t = new Date(ts || Date.now());
    const sec = Math.floor((Date.now() - t.getTime()) / 1000);
    if (Number.isNaN(sec)) return "-";
    if (sec < 60) return `${sec}s`;
    if (sec < 3600) return `${Math.floor(sec / 60)}m`;
    if (sec < 86400) return `${Math.floor(sec / 3600)}h`;
    return `${Math.floor(sec / 86400)}d`;
}

function loadEventsFromAgents() {
    const list = document.getElementById("events-list");
    list.innerHTML = "";
    const now = new Date();
    const header = document.createElement("div");
    header.className = "event-item";
    header.innerHTML = `<span class="event-time">[${now.toLocaleTimeString("en-US", { hour12: false })}]</span> listener lab heartbeat`;
    list.appendChild(header);

    cachedAgents.slice(0, 50).forEach((a) => {
        const item = document.createElement("div");
        item.className = "event-item";
        item.innerHTML = `<span class="event-time">[${new Date(a.last_seen || now).toLocaleTimeString("en-US", { hour12: false })}]</span> ${a.hostname || "agent"} (${a.agent_id?.slice(0, 8)}) status=${a.status}`;
        list.appendChild(item);
    });

    cachedListeners.slice(0, 20).forEach((l) => {
        const item = document.createElement("div");
        item.className = "event-item";
        item.innerHTML = `<span class="event-time">[${new Date().toLocaleTimeString("en-US", { hour12: false })}]</span> listener ${l.name} ${l.protocol}://${l.host}:${l.port}`;
        list.appendChild(item);
    });
}

async function loadListeners() {
    try {
        const res = await fetch(`${API}/listeners/`);
        const listeners = await res.json();
        cachedListeners = Array.isArray(listeners) ? listeners : [];
    } catch (e) {
        addConsoleLog(`[-] listeners fetch failed: ${e.message}`, "error");
    }
}

async function loadListenerProfiles() {
    try {
        const res = await fetch(`${API}/listeners/profiles/list`);
        const profiles = await res.json();
        cachedListenerProfiles = Array.isArray(profiles) ? profiles : [];
    } catch (e) {
        // keep silent; older API might not have profiles
        cachedListenerProfiles = [];
    }
}

function renderListenersTable() {
    const tbody = document.getElementById("listeners-tbody");
    if (!tbody) return;
    tbody.innerHTML = "";

    if (!cachedListeners.length) {
        tbody.innerHTML = '<tr class="loading"><td colspan="7">No listeners</td></tr>';
        selectedListenerId = null;
        syncListenerButtons();
        return;
    }

    // Auto-select first listener if none selected (prevents disabled UI)
    if (!selectedListenerId && cachedListeners[0]?.listener_id) {
        selectedListenerId = cachedListeners[0].listener_id;
    }

    cachedListeners.forEach((l) => {
        const tr = document.createElement("tr");
        tr.className = (l.listener_id && l.listener_id === selectedListenerId) ? "selected" : "";
        tr.addEventListener("click", () => {
            selectedListenerId = l.listener_id || null;
            renderListenersTable();
        });
        const status = (l.status || (l.enabled ? "online" : "offline")).toString().toLowerCase();
        tr.innerHTML = `
            <td>${l.name ?? "-"}</td>
            <td>${l.protocol ?? "-"}</td>
            <td>${l.host ?? "-"}</td>
            <td>${l.port ?? "-"}</td>
            <td>${l.profile ?? "-"}</td>
            <td>${status}</td>
            <td title="${l.listener_id ?? "-"}">${l.listener_id ?? "-"}</td>
        `;
        tbody.appendChild(tr);
    });

    // If selected was deleted, reset
    if (selectedListenerId && !cachedListeners.some(l => l.listener_id === selectedListenerId)) {
        selectedListenerId = null;
    }
    syncListenerButtons();
}

function syncListenerButtons() {
    const removeBtn = document.getElementById("listener-remove-btn");
    const editBtn = document.getElementById("listener-edit-btn");
    const startBtn = document.getElementById("listener-start-btn");
    const stopBtn = document.getElementById("listener-stop-btn");
    const statsBtn = document.getElementById("listener-stats-btn");
    const exportBtn = document.getElementById("listener-export-btn");
    if (!removeBtn || !editBtn || !startBtn || !stopBtn || !statsBtn || !exportBtn) return;
    const enabled = Boolean(selectedListenerId);
    removeBtn.disabled = !enabled;
    editBtn.disabled = !enabled;
    // Start/Stop/Stats/Export are always clickable; they show a message if no selection.
    startBtn.disabled = false;
    stopBtn.disabled = false;
    statsBtn.disabled = false;
    exportBtn.disabled = false;
}

function openListenerModal(mode = "create") {
    const title = document.getElementById("listener-modal-title");
    const idField = document.getElementById("listener-id");
    const nameEl = document.getElementById("listener-name");
    const protocolEl = document.getElementById("listener-protocol");
    const profileEl = document.getElementById("listener-profile");
    const hostEl = document.getElementById("listener-host");
    const portEl = document.getElementById("listener-port");
    const sslEl = document.getElementById("listener-ssl");
    const intervalEl = document.getElementById("listener-interval");
    const uaEl = document.getElementById("listener-ua");
    const domainFrontEl = document.getElementById("listener-domain-front");
    const configJsonEl = document.getElementById("listener-config-json");
    const modal = document.getElementById("listener-modal");

    if (!title || !idField || !nameEl || !protocolEl || !profileEl || !hostEl || !portEl || !sslEl || !intervalEl || !uaEl || !domainFrontEl || !configJsonEl || !modal) {
        addConsoleLog("[-] listener modal elements missing (hard refresh Ctrl+F5)", "error");
        return;
    }

    // Populate profiles list (best effort)
    if (cachedListenerProfiles.length) {
        const current = profileEl.value;
        profileEl.innerHTML = "";
        cachedListenerProfiles.forEach((p) => {
            const opt = document.createElement("option");
            opt.value = p.type;
            opt.textContent = p.type;
            profileEl.appendChild(opt);
        });
        if (current) profileEl.value = current;
    }

    if (mode === "edit") {
        const l = cachedListeners.find(x => x.listener_id === selectedListenerId);
        if (!l) {
            addConsoleLog("[-] select a listener first", "error");
            return;
        }
        title.textContent = "Edit Listener";
        idField.value = l.listener_id || "";
        nameEl.value = l.name || "";
        protocolEl.value = (l.protocol || "https").toLowerCase();
        profileEl.value = (l.profile || "default").toLowerCase();
        hostEl.value = l.host || "0.0.0.0";
        portEl.value = String(l.port ?? 443);
        sslEl.checked = Boolean(l.use_ssl ?? (protocolEl.value === "https"));
        intervalEl.value = String(l.beacon_interval ?? 5);
        uaEl.value = l.user_agent || "";
        domainFrontEl.value = l.domain_front || "";
        configJsonEl.value = l.config ? JSON.stringify(l.config, null, 2) : "";
    } else {
        title.textContent = "Create Listener";
        idField.value = "";
        nameEl.value = "";
        protocolEl.value = "https";
        profileEl.value = "default";
        hostEl.value = "127.0.0.1";
        portEl.value = "443";
        sslEl.checked = true;
        intervalEl.value = "5";
        uaEl.value = "LabSimulator/1.0";
        domainFrontEl.value = "";
        configJsonEl.value = "";
    }

    modal.classList.add("active");
}

function closeListenerModal() {
    document.getElementById("listener-modal").classList.remove("active");
}

async function createListener() {
    const existingId = (document.getElementById("listener-id").value || "").trim();
    const name = document.getElementById("listener-name").value.trim();
    const protocol = document.getElementById("listener-protocol").value;
    const profile = document.getElementById("listener-profile").value;
    const host = document.getElementById("listener-host").value.trim() || "127.0.0.1";
    const port = parseInt(document.getElementById("listener-port").value, 10);
    const use_ssl = document.getElementById("listener-ssl").checked;
    const beacon_interval = parseInt(document.getElementById("listener-interval").value, 10);
    const user_agent = document.getElementById("listener-ua").value.trim();
    const domain_front = document.getElementById("listener-domain-front").value.trim();
    const configJsonRaw = document.getElementById("listener-config-json").value.trim();
    let config = {};

    if (!name) {
        addConsoleLog("[-] listener name is required", "error");
        return;
    }
    if (!Number.isInteger(port) || port <= 0 || port > 65535) {
        addConsoleLog("[-] invalid listener port", "error");
        return;
    }
    if (!Number.isInteger(beacon_interval) || beacon_interval <= 0) {
        addConsoleLog("[-] invalid beacon interval", "error");
        return;
    }
    if (configJsonRaw) {
        try {
            config = JSON.parse(configJsonRaw);
        } catch (e) {
            addConsoleLog(`[-] invalid config JSON: ${e.message}`, "error");
            return;
        }
    }

    try {
        const isEdit = Boolean(existingId);
        const url = isEdit ? `${API}/listeners/${encodeURIComponent(existingId)}` : `${API}/listeners/`;
        const method = isEdit ? "PUT" : "POST";
        const res = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                name,
                protocol,
                host,
                port,
                profile,
                use_ssl,
                beacon_interval,
                user_agent: user_agent || undefined,
                domain_front: domain_front || undefined,
                config
            })
        });

        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] listener save failed: ${data.detail || res.statusText}`, "error");
            return;
        }

        addConsoleLog(isEdit ? `[+] listener updated: ${data.name} (${data.listener_id})` : `[+] listener created: ${data.name} (${data.listener_id})`, "success");
        toast(isEdit ? "Listener updated" : "Listener created", "success");
        closeListenerModal();
        await loadListeners();
        renderListenersTable();
        switchBottomTab("listeners");
    } catch (e) {
        addConsoleLog(`[-] create listener error: ${e.message}`, "error");
    }
}

async function startSelectedListener() {
    if (!selectedListenerId) {
        addConsoleLog("[-] select a listener first", "error");
        return;
    }
    try {
        const res = await fetch(`${API}/listeners/${encodeURIComponent(selectedListenerId)}/start`, { method: "POST" });
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] start failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        addConsoleLog(`[+] listener started: ${selectedListenerId}`, "success");
        toast("Listener started", "success");
        await loadListeners();
        renderListenersTable();
    } catch (e) {
        addConsoleLog(`[-] start error: ${e.message}`, "error");
    }
}

async function stopSelectedListener() {
    if (!selectedListenerId) {
        addConsoleLog("[-] select a listener first", "error");
        return;
    }
    try {
        const res = await fetch(`${API}/listeners/${encodeURIComponent(selectedListenerId)}/stop`, { method: "POST" });
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] stop failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        addConsoleLog(`[+] listener stopped: ${selectedListenerId}`, "success");
        toast("Listener stopped", "success");
        await loadListeners();
        renderListenersTable();
    } catch (e) {
        addConsoleLog(`[-] stop error: ${e.message}`, "error");
    }
}

async function showSelectedListenerStats() {
    if (!selectedListenerId) {
        addConsoleLog("[-] select a listener first", "error");
        return;
    }
    try {
        const res = await fetch(`${API}/listeners/${encodeURIComponent(selectedListenerId)}/stats`);
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] stats failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        addConsoleLog(`[*] listener stats: ${data.name} (${data.listener_id})`, "info");
        addConsoleLog(`    endpoint: ${data.endpoint}`, "info");
        addConsoleLog(`    stats: ${JSON.stringify(data.stats || {}, null, 2)}`, "info");
    } catch (e) {
        addConsoleLog(`[-] stats error: ${e.message}`, "error");
    }
}

async function exportSelectedListener() {
    if (!selectedListenerId) {
        addConsoleLog("[-] select a listener first", "error");
        return;
    }
    try {
        const res = await fetch(`${API}/listeners/${encodeURIComponent(selectedListenerId)}/export`);
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] export failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        const txt = data.profile_json || "";
        addConsoleLog(`[*] export (copy/paste):`, "info");
        addConsoleLog(txt, "info");
        if (navigator.clipboard && txt) {
            await navigator.clipboard.writeText(txt);
            toast("Export copied to clipboard", "info");
        }
    } catch (e) {
        addConsoleLog(`[-] export error: ${e.message}`, "error");
    }
}

async function removeSelectedListener() {
    if (!selectedListenerId) return;
    if (!confirm(`Remove listener ${selectedListenerId}?`)) return;
    try {
        const res = await fetch(`${API}/listeners/${encodeURIComponent(selectedListenerId)}`, { method: "DELETE" });
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] remove failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        addConsoleLog(`[+] listener removed: ${selectedListenerId}`, "success");
        toast("Listener removed", "success");
        selectedListenerId = null;
        await loadListeners();
        renderListenersTable();
    } catch (e) {
        addConsoleLog(`[-] remove error: ${e.message}`, "error");
    }
}

async function showAgentDetails(agentId) {
    try {
        const res = await fetch(`${API}/agents/${agentId}`);
        const agent = await res.json();
        currentAgent = agent;
        const body = document.getElementById("modal-body");
        body.innerHTML = `
            <div class="detail-row"><div class="detail-label">Agent ID</div><div class="detail-value">${agent.agent_id ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">Hostname</div><div class="detail-value">${agent.hostname ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">Username</div><div class="detail-value">${agent.username ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">IP</div><div class="detail-value">${agent.ip_address ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">OS</div><div class="detail-value">${agent.operating_system ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">Status</div><div class="detail-value">${agent.status ?? "-"}</div></div>
            <div class="detail-row"><div class="detail-label">Last seen</div><div class="detail-value">${agent.last_seen ?? "-"}</div></div>
        `;
        document.getElementById("agent-modal").classList.add("active");
    } catch (e) {
        addConsoleLog(`[-] details fetch failed: ${e.message}`, "error");
    }
}

function closeModal() {
    document.getElementById("agent-modal").classList.remove("active");
    currentAgent = null;
}

async function killAgent() {
    if (!currentAgent) return;
    try {
        const res = await fetch(`${API}/agents/${encodeURIComponent(currentAgent.agent_id)}`, { method: "DELETE" });
        const data = await res.json();
        if (!res.ok) {
            addConsoleLog(`[-] remove agent failed: ${data.detail || res.statusText}`, "error");
            return;
        }
        addConsoleLog(`[+] simulated agent removed: ${currentAgent.agent_id?.slice(0, 8)}`, "success");
        closeModal();
        await loadAgents();
    } catch (e) {
        addConsoleLog(`[-] remove agent error: ${e.message}`, "error");
    }
}

function setupSortableTables() {
    document.querySelectorAll("table thead th[data-sort-key]").forEach((th) => {
        th.addEventListener("click", () => {
            const table = th.closest("table");
            const key = parseInt(th.dataset.sortKey, 10);
            sortTableByColumn(table, key);
        });
    });
}

function sortTableByColumn(table, column) {
    const tbody = table?.querySelector("tbody");
    if (!tbody) return;
    const rows = Array.from(tbody.querySelectorAll("tr")).filter(r => !r.classList.contains("loading"));
    if (!rows.length) return;
    const asc = !(table.dataset.sortAsc === "true");
    rows.sort((a, b) => {
        const av = (a.children[column]?.textContent || "").trim().toLowerCase();
        const bv = (b.children[column]?.textContent || "").trim().toLowerCase();
        const an = Number(av);
        const bn = Number(bv);
        if (!Number.isNaN(an) && !Number.isNaN(bn)) return asc ? an - bn : bn - an;
        return asc ? av.localeCompare(bv) : bv.localeCompare(av);
    });
    tbody.innerHTML = "";
    rows.forEach(r => tbody.appendChild(r));
    table.dataset.sortAsc = asc ? "true" : "false";
}

function openCmdk() {
    const modal = document.getElementById("cmdk-modal");
    if (!modal) return;
    modal.classList.add("active");
    const input = document.getElementById("cmdk-input");
    if (input) {
        input.value = "";
        activeCmdkIndex = 0;
        renderCmdkList();
        setTimeout(() => input.focus(), 0);
    }
}

function closeCmdk() {
    const modal = document.getElementById("cmdk-modal");
    if (modal) modal.classList.remove("active");
}

function renderCmdkList() {
    const input = document.getElementById("cmdk-input");
    const list = document.getElementById("cmdk-list");
    if (!input || !list) return;
    const q = input.value.trim().toLowerCase();
    const filtered = CMDK_ACTIONS.filter(a => a.label.toLowerCase().includes(q));
    if (activeCmdkIndex >= filtered.length) activeCmdkIndex = 0;
    list.innerHTML = "";
    filtered.forEach((a, idx) => {
        const item = document.createElement("div");
        item.className = `cmdk-item${idx === activeCmdkIndex ? " active" : ""}`;
        item.textContent = a.label;
        item.addEventListener("click", () => {
            a.run();
            closeCmdk();
            toast(a.label, "info");
        });
        list.appendChild(item);
    });
}

function onCmdkKeydown(e) {
    const input = document.getElementById("cmdk-input");
    const q = (input?.value || "").trim().toLowerCase();
    const filtered = CMDK_ACTIONS.filter(a => a.label.toLowerCase().includes(q));
    if (!filtered.length) return;
    if (e.key === "ArrowDown") {
        e.preventDefault();
        activeCmdkIndex = (activeCmdkIndex + 1) % filtered.length;
        renderCmdkList();
    } else if (e.key === "ArrowUp") {
        e.preventDefault();
        activeCmdkIndex = (activeCmdkIndex - 1 + filtered.length) % filtered.length;
        renderCmdkList();
    } else if (e.key === "Enter") {
        e.preventDefault();
        filtered[activeCmdkIndex].run();
        closeCmdk();
        toast(filtered[activeCmdkIndex].label, "info");
    }
}
