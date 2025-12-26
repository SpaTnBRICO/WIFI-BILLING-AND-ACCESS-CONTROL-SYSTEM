
// 1. Sidebar Toggle Logic
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    sidebar.classList.toggle('open');
    overlay.classList.toggle('active');
}

// 2. Live Clock
function startClock() {
    const clock = document.getElementById('live-clock');
    setInterval(() => {
        const now = new Date();
        clock.innerText = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }, 1000);
}

// 3. Populate Table Data
const clientData = [
    { name: "Android-Device-77", ip: "10.0.0.52", mac: "44:61:32:88:A1:CC" },
    { name: "Desktop-Office-Main", ip: "10.0.0.10", mac: "BC:5F:F4:11:42:01" },
    { name: "iPhone-of-Sarah", ip: "10.0.0.89", mac: "82:11:AC:33:90:88" },
    { name: "Unknown-Broadcom", ip: "10.0.0.142", mac: "00:E0:4C:68:01:AF" }
];

function loadTable() {
    const tbody = document.getElementById('client-table');
    tbody.innerHTML = clientData.map(client => `
        <tr>
            <td><div style="font-weight:600">${client.name}</div></td>
            <td style="color: var(--text-dim)">${client.ip}</td>
            <td style="font-family: monospace; font-size: 0.85rem">${client.mac}</td>
            <td><span class="status-pill status-online">Online</span></td>
            <td>
                <button class="btn-action btn-kick" onclick="handleAction('Kicking ${client.name}')">Kick</button>
                <button class="btn-action btn-block" onclick="handleAction('Blocking ${client.name}')">Block</button>
            </td>
        </tr>
    `).join('');
}

function handleAction(msg) {
    alert("System Command: " + msg);
}

function refreshData() {
    const btn = event.currentTarget;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    setTimeout(() => {
        loadTable();
        btn.innerHTML = '<i class="fas fa-sync-alt"></i> Refresh';
    }, 800);
}

// 4. Randomize Active Users for "Live" effect
setInterval(() => {
    const el = document.getElementById('user-count');
    let val = parseInt(el.innerText);
    el.innerText = val + (Math.random() > 0.5 ? 1 : -1);
}, 5000);

// Init
window.onload = () => {
    startClock();
    loadTable();
};

// Close sidebar on link click (Mobile)
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
        if(window.innerWidth <= 992) toggleSidebar();
    });
});
