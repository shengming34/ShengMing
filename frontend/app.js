const API_BASE = window.API_BASE_URL || "http://localhost:8000/api";
const TIME_ZONE = "Asia/Shanghai";

const assetTable = document.getElementById("assetTable");
const ipamTable = document.getElementById("ipamTable");
const backupTable = document.getElementById("backupTable");
const nodeTable = document.getElementById("nodeTable");
const linkTable = document.getElementById("linkTable");
const logTable = document.getElementById("logTable");
const recentLogs = document.getElementById("recentLogs");
const systemSummary = document.getElementById("systemSummary");

const totalAssets = document.getElementById("totalAssets");
const totalIpam = document.getElementById("totalIpam");
const totalBackups = document.getElementById("totalBackups");
const totalNodes = document.getElementById("totalNodes");
const totalLinks = document.getElementById("totalLinks");
const totalLogs = document.getElementById("totalLogs");
const beijingTime = document.getElementById("beijingTime");
const apiBaseLabel = document.getElementById("apiBase");

apiBaseLabel.textContent = API_BASE;

initNavigation();
initForms();
refreshAll();

setInterval(() => {
  beijingTime.textContent = formatDate(new Date().toISOString());
}, 1000);

function initNavigation() {
  const navItems = document.querySelectorAll(".nav-item");
  navItems.forEach((item) => {
    item.addEventListener("click", () => {
      navItems.forEach((btn) => btn.classList.remove("active"));
      item.classList.add("active");
      document.querySelectorAll(".section").forEach((section) => {
        section.classList.toggle("active", section.id === item.dataset.target);
      });
    });
  });
  document.querySelector(".section")?.classList.add("active");
}

function initForms() {
  document.getElementById("assetForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "assets", loadAssets);
  });
  document.getElementById("ipamForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "ipam", loadIpam);
  });
  document.getElementById("backupForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "backups", loadBackups);
  });
  document.getElementById("nodeForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "topology/nodes", loadTopology);
  });
  document.getElementById("linkForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "topology/links", loadTopology);
  });
  document.getElementById("logForm").addEventListener("submit", (event) => {
    handleFormSubmit(event, "logs", loadLogs);
  });
  document.getElementById("systemForm").addEventListener("submit", handleSystemUpdate);

  document.getElementById("refreshOverview").addEventListener("click", loadOverview);
  document.getElementById("refreshAssets").addEventListener("click", loadAssets);
  document.getElementById("refreshIpam").addEventListener("click", loadIpam);
  document.getElementById("refreshBackups").addEventListener("click", loadBackups);
  document.getElementById("refreshTopology").addEventListener("click", loadTopology);
  document.getElementById("refreshLogs").addEventListener("click", loadLogs);
  document.getElementById("refreshSystem").addEventListener("click", loadSystem);
}

async function refreshAll() {
  await Promise.all([
    loadOverview(),
    loadAssets(),
    loadIpam(),
    loadBackups(),
    loadTopology(),
    loadLogs(),
    loadSystem(),
  ]);
}

async function handleFormSubmit(event, path, refresh) {
  event.preventDefault();
  const form = event.target;
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  await fetch(`${API_BASE}/${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  form.reset();
  await refresh();
  await loadOverview();
}

async function handleSystemUpdate(event) {
  event.preventDefault();
  const form = event.target;
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  Object.keys(payload).forEach((key) => {
    if (!payload[key]) {
      delete payload[key];
    }
  });

  if (Object.keys(payload).length === 0) {
    return;
  }

  await fetch(`${API_BASE}/system`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  form.reset();
  await loadSystem();
}

async function loadOverview() {
  const response = await fetch(`${API_BASE}/overview`);
  const overview = await response.json();

  totalAssets.textContent = overview.counts.assets;
  totalIpam.textContent = overview.counts.ipam;
  totalBackups.textContent = overview.counts.backups;
  totalNodes.textContent = overview.counts.topology_nodes;
  totalLinks.textContent = overview.counts.topology_links;
  totalLogs.textContent = overview.counts.logs;
  beijingTime.textContent = formatDate(overview.timestamp);

  recentLogs.innerHTML = "";
  overview.recent_logs.forEach((log) => {
    const item = document.createElement("li");
    item.textContent = `${log.module}｜${log.level}｜${log.message}｜${formatDate(log.created_at)}`;
    recentLogs.appendChild(item);
  });
}

async function loadAssets() {
  const response = await fetch(`${API_BASE}/assets`);
  const assets = await response.json();

  assetTable.innerHTML = "";
  assets.forEach((asset) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${asset.name}</td>
      <td>${asset.category}</td>
      <td>${asset.owner}</td>
      <td><span class="pill">${asset.status}</span></td>
      <td>${asset.location}</td>
      <td>${formatDate(asset.updated_at)}</td>
      <td>
        <button class="ghost" data-id="${asset.id}" data-path="assets">删除</button>
      </td>
    `;
    assetTable.appendChild(row);
  });
  bindDeleteButtons(assetTable, loadAssets);
}

async function loadIpam() {
  const response = await fetch(`${API_BASE}/ipam`);
  const records = await response.json();

  ipamTable.innerHTML = "";
  records.forEach((record) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${record.ip_address}</td>
      <td>${record.subnet}</td>
      <td>${record.owner}</td>
      <td><span class="pill">${record.status}</span></td>
      <td>${record.device}</td>
      <td>${formatDate(record.updated_at)}</td>
      <td>
        <button class="ghost" data-id="${record.id}" data-path="ipam">删除</button>
      </td>
    `;
    ipamTable.appendChild(row);
  });
  bindDeleteButtons(ipamTable, loadIpam);
}

async function loadBackups() {
  const response = await fetch(`${API_BASE}/backups`);
  const backups = await response.json();

  backupTable.innerHTML = "";
  backups.forEach((backup) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${backup.device}</td>
      <td>${backup.config_name}</td>
      <td><span class="pill">${backup.status}</span></td>
      <td>${formatDate(backup.backup_time || backup.updated_at)}</td>
      <td>${backup.operator}</td>
      <td>${formatDate(backup.updated_at)}</td>
      <td>
        <button class="ghost" data-id="${backup.id}" data-path="backups">删除</button>
      </td>
    `;
    backupTable.appendChild(row);
  });
  bindDeleteButtons(backupTable, loadBackups);
}

async function loadTopology() {
  const [nodesResponse, linksResponse] = await Promise.all([
    fetch(`${API_BASE}/topology/nodes`),
    fetch(`${API_BASE}/topology/links`),
  ]);
  const nodes = await nodesResponse.json();
  const links = await linksResponse.json();

  nodeTable.innerHTML = "";
  nodes.forEach((node) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${node.name}</td>
      <td>${node.node_type}</td>
      <td><span class="pill">${node.status}</span></td>
      <td>${node.location}</td>
      <td>${formatDate(node.updated_at)}</td>
      <td>
        <button class="ghost" data-id="${node.id}" data-path="topology/nodes">删除</button>
      </td>
    `;
    nodeTable.appendChild(row);
  });
  bindDeleteButtons(nodeTable, loadTopology);

  linkTable.innerHTML = "";
  links.forEach((link) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${link.source}</td>
      <td>${link.target}</td>
      <td>${link.link_type}</td>
      <td>${link.bandwidth}</td>
      <td><span class="pill">${link.status}</span></td>
      <td>${formatDate(link.updated_at)}</td>
      <td>
        <button class="ghost" data-id="${link.id}" data-path="topology/links">删除</button>
      </td>
    `;
    linkTable.appendChild(row);
  });
  bindDeleteButtons(linkTable, loadTopology);
}

async function loadLogs() {
  const response = await fetch(`${API_BASE}/logs`);
  const logs = await response.json();

  logTable.innerHTML = "";
  logs.forEach((log) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${log.module}</td>
      <td>${log.level}</td>
      <td>${log.message}</td>
      <td>${formatDate(log.created_at)}</td>
    `;
    logTable.appendChild(row);
  });
}

async function loadSystem() {
  const response = await fetch(`${API_BASE}/system`);
  const system = await response.json();

  systemSummary.innerHTML = `
    <li><span>平台名称</span><strong>${system.platform_name}</strong></li>
    <li><span>时区</span><strong>${system.timezone}</strong></li>
    <li><span>维护窗口</span><strong>${system.maintenance_window}</strong></li>
    <li><span>联系方式</span><strong>${system.contact}</strong></li>
    <li><span>最近更新</span><strong>${formatDate(system.updated_at)}</strong></li>
  `;
}

function bindDeleteButtons(container, refresh) {
  container.querySelectorAll("button[data-id]").forEach((button) => {
    button.addEventListener("click", async () => {
      const path = button.dataset.path;
      await fetch(`${API_BASE}/${path}/${button.dataset.id}`, { method: "DELETE" });
      await refresh();
      await loadOverview();
    });
  });
}

function formatDate(value) {
  if (!value) {
    return "--";
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString("zh-CN", { timeZone: TIME_ZONE });
}
