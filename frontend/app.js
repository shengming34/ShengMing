const API_BASE = window.API_BASE_URL || "http://localhost:8000/api";
const TIME_ZONE = "Asia/Shanghai";

const state = {
  assets: [],
  ipam: [],
  backups: [],
  nodes: [],
  links: [],
  logs: [],
  editing: null,
};

const refs = {
  assetTable: document.getElementById("assetTable"),
  ipamTable: document.getElementById("ipamTable"),
  backupTable: document.getElementById("backupTable"),
  nodeTable: document.getElementById("nodeTable"),
  linkTable: document.getElementById("linkTable"),
  logTable: document.getElementById("logTable"),
  recentLogs: document.getElementById("recentLogs"),
  systemSummary: document.getElementById("systemSummary"),
  topologyPreview: document.getElementById("topologyPreview"),
  beijingTime: document.getElementById("beijingTime"),
  apiBase: document.getElementById("apiBase"),
  toast: document.getElementById("toast"),
  assetSearch: document.getElementById("assetSearch"),
  totalAssets: document.getElementById("totalAssets"),
  totalIpam: document.getElementById("totalIpam"),
  totalBackups: document.getElementById("totalBackups"),
  totalNodes: document.getElementById("totalNodes"),
  totalLinks: document.getElementById("totalLinks"),
  totalLogs: document.getElementById("totalLogs"),
};

refs.apiBase.textContent = API_BASE;
init();

function init() {
  initNavigation();
  bindEvents();
  refreshAll();

  setInterval(() => {
    refs.beijingTime.textContent = formatDate(new Date().toISOString());
  }, 1000);
}

function initNavigation() {
  const navItems = document.querySelectorAll(".nav-item");
  navItems.forEach((item) => {
    item.addEventListener("click", () => {
      navItems.forEach((x) => x.classList.remove("active"));
      item.classList.add("active");
      document.querySelectorAll(".section").forEach((section) => {
        section.classList.toggle("active", section.id === item.dataset.target);
      });
    });
  });
  document.querySelector(".section")?.classList.add("active");
}

function bindEvents() {
  document.getElementById("assetForm").addEventListener("submit", (e) => submitForm(e, "assets", loadAssets));
  document.getElementById("ipamForm").addEventListener("submit", (e) => submitForm(e, "ipam", loadIpam));
  document.getElementById("backupForm").addEventListener("submit", (e) => submitForm(e, "backups", loadBackups));
  document.getElementById("nodeForm").addEventListener("submit", (e) => submitForm(e, "topology/nodes", loadTopology));
  document.getElementById("linkForm").addEventListener("submit", (e) => submitForm(e, "topology/links", loadTopology));
  document.getElementById("logForm").addEventListener("submit", (e) => submitForm(e, "logs", loadLogs));
  document.getElementById("systemForm").addEventListener("submit", submitSystem);

  document.getElementById("refreshOverview").addEventListener("click", loadOverview);
  document.getElementById("refreshAssets").addEventListener("click", loadAssets);
  document.getElementById("refreshIpam").addEventListener("click", loadIpam);
  document.getElementById("refreshBackups").addEventListener("click", loadBackups);
  document.getElementById("refreshTopology").addEventListener("click", loadTopology);
  document.getElementById("refreshLogs").addEventListener("click", loadLogs);
  document.getElementById("refreshSystem").addEventListener("click", loadSystem);
  document.getElementById("clearLogs").addEventListener("click", clearLogs);

  refs.assetSearch.addEventListener("input", renderAssetTable);
}

async function refreshAll() {
  await Promise.all([loadOverview(), loadAssets(), loadIpam(), loadBackups(), loadTopology(), loadLogs(), loadSystem()]);
}

async function submitForm(event, path, refresh) {
  event.preventDefault();
  const form = event.target;
  const payload = Object.fromEntries(new FormData(form).entries());

  const editId = form.dataset.editId;
  const method = editId ? "PUT" : "POST";
  const target = editId ? `${API_BASE}/${path}/${editId}` : `${API_BASE}/${path}`;

  const res = await fetch(target, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    toast("操作失败，请检查输入", true);
    return;
  }

  form.reset();
  delete form.dataset.editId;
  form.querySelector("button[type='submit']").textContent = form.id === "systemForm" ? "保存配置" : form.querySelector("button[type='submit']").textContent.includes("保存") ? "新增" : form.querySelector("button[type='submit']").textContent;
  await refresh();
  await loadOverview();
  toast(editId ? "更新成功" : "新增成功");
}

async function submitSystem(event) {
  event.preventDefault();
  const form = event.target;
  const payload = Object.fromEntries(new FormData(form).entries());
  Object.keys(payload).forEach((k) => {
    if (!payload[k]) delete payload[k];
  });
  if (Object.keys(payload).length === 0) return;

  const res = await fetch(`${API_BASE}/system`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    toast("保存失败", true);
    return;
  }
  form.reset();
  await loadSystem();
  toast("系统配置已保存");
}

async function loadOverview() {
  const res = await fetch(`${API_BASE}/overview`);
  const data = await res.json();

  refs.totalAssets.textContent = data.counts.assets;
  refs.totalIpam.textContent = data.counts.ipam;
  refs.totalBackups.textContent = data.counts.backups;
  refs.totalNodes.textContent = data.counts.topology_nodes;
  refs.totalLinks.textContent = data.counts.topology_links;
  refs.totalLogs.textContent = data.counts.logs;
  refs.beijingTime.textContent = formatDate(data.timestamp);

  refs.recentLogs.innerHTML = "";
  data.recent_logs.forEach((log) => {
    const li = document.createElement("li");
    li.textContent = `${log.module}｜${log.level}｜${log.message}｜${formatDate(log.created_at)}`;
    refs.recentLogs.appendChild(li);
  });
}

async function loadAssets() {
  const res = await fetch(`${API_BASE}/assets`);
  state.assets = await res.json();
  renderAssetTable();
}

function renderAssetTable() {
  const keyword = refs.assetSearch.value.trim().toLowerCase();
  const list = state.assets.filter((x) => `${x.name}${x.owner}`.toLowerCase().includes(keyword));

  refs.assetTable.innerHTML = "";
  list.forEach((item) => {
    refs.assetTable.appendChild(rowTemplate(item, [
      item.name,
      item.category,
      item.owner,
      `<span class="pill">${item.status}</span>`,
      item.location,
      formatDate(item.updated_at),
    ], "assets"));
  });
}

async function loadIpam() {
  const res = await fetch(`${API_BASE}/ipam`);
  state.ipam = await res.json();
  refs.ipamTable.innerHTML = "";
  state.ipam.forEach((item) => {
    refs.ipamTable.appendChild(rowTemplate(item, [
      item.ip_address,
      item.subnet,
      item.owner,
      `<span class="pill">${item.status}</span>`,
      item.device,
      formatDate(item.updated_at),
    ], "ipam"));
  });
}

async function loadBackups() {
  const res = await fetch(`${API_BASE}/backups`);
  state.backups = await res.json();
  refs.backupTable.innerHTML = "";
  state.backups.forEach((item) => {
    refs.backupTable.appendChild(rowTemplate(item, [
      item.device,
      item.config_name,
      `<span class="pill">${item.status}</span>`,
      formatDate(item.backup_time || item.updated_at),
      item.operator,
      formatDate(item.updated_at),
    ], "backups"));
  });
}

async function loadTopology() {
  const [nodesRes, linksRes] = await Promise.all([
    fetch(`${API_BASE}/topology/nodes`),
    fetch(`${API_BASE}/topology/links`),
  ]);
  state.nodes = await nodesRes.json();
  state.links = await linksRes.json();

  refs.nodeTable.innerHTML = "";
  state.nodes.forEach((item) => {
    refs.nodeTable.appendChild(rowTemplate(item, [
      item.name,
      item.node_type,
      `<span class="pill">${item.status}</span>`,
      item.location,
      formatDate(item.updated_at),
    ], "topology/nodes"));
  });

  refs.linkTable.innerHTML = "";
  state.links.forEach((item) => {
    refs.linkTable.appendChild(rowTemplate(item, [
      item.source,
      item.target,
      item.link_type,
      item.bandwidth,
      `<span class="pill">${item.status}</span>`,
      formatDate(item.updated_at),
    ], "topology/links"));
  });

  refs.topologyPreview.innerHTML = state.links.length
    ? state.links.map((x) => `${x.source}  ⇄  ${x.target}  (${x.bandwidth} / ${x.status})`).join("<br>")
    : "暂无链路数据";
}

async function loadLogs() {
  const res = await fetch(`${API_BASE}/logs`);
  state.logs = await res.json();

  refs.logTable.innerHTML = "";
  state.logs.forEach((item) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${item.module}</td>
      <td>${item.level}</td>
      <td>${item.message}</td>
      <td>${formatDate(item.created_at)}</td>
      <td><button class="danger small" data-action="delete-log" data-id="${item.id}">删除</button></td>
    `;
    refs.logTable.appendChild(tr);
  });

  refs.logTable.querySelectorAll("button[data-action='delete-log']").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch(`${API_BASE}/logs/${btn.dataset.id}`, { method: "DELETE" });
      await loadLogs();
      await loadOverview();
      toast("日志已删除");
    });
  });
}

async function clearLogs() {
  await fetch(`${API_BASE}/logs`, { method: "DELETE" });
  await loadLogs();
  await loadOverview();
  toast("日志已清空");
}

async function loadSystem() {
  const res = await fetch(`${API_BASE}/system`);
  const system = await res.json();

  refs.systemSummary.innerHTML = `
    <li><span>平台名称</span><strong>${system.platform_name}</strong></li>
    <li><span>时区</span><strong>${system.timezone}</strong></li>
    <li><span>维护窗口</span><strong>${system.maintenance_window}</strong></li>
    <li><span>联系方式</span><strong>${system.contact}</strong></li>
    <li><span>最近更新</span><strong>${formatDate(system.updated_at)}</strong></li>
  `;
}

function rowTemplate(item, columns, path) {
  const tr = document.createElement("tr");
  tr.innerHTML = `${columns.map((x) => `<td>${x}</td>`).join("")}
    <td>
      <div class="actions">
        <button class="ghost small" data-action="edit">编辑</button>
        <button class="danger small" data-action="delete">删除</button>
      </div>
    </td>
  `;

  tr.querySelector("button[data-action='delete']").addEventListener("click", async () => {
    await fetch(`${API_BASE}/${path}/${item.id}`, { method: "DELETE" });
    await reloadByPath(path);
    await loadOverview();
    toast("删除成功");
  });

  tr.querySelector("button[data-action='edit']").addEventListener("click", () => fillForm(path, item));
  return tr;
}

function fillForm(path, item) {
  const map = {
    assets: "assetForm",
    ipam: "ipamForm",
    backups: "backupForm",
    "topology/nodes": "nodeForm",
    "topology/links": "linkForm",
  };
  const form = document.getElementById(map[path]);
  if (!form) return;

  Object.keys(item).forEach((key) => {
    const input = form.querySelector(`[name='${key}']`);
    if (input) input.value = item[key] ?? "";
  });
  form.dataset.editId = item.id;
  form.querySelector("button[type='submit']").textContent = "保存更新";
  form.scrollIntoView({ behavior: "smooth", block: "center" });
  toast("已载入编辑数据");
}

async function reloadByPath(path) {
  if (path === "assets") return loadAssets();
  if (path === "ipam") return loadIpam();
  if (path === "backups") return loadBackups();
  return loadTopology();
}

function formatDate(value) {
  if (!value) return "--";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleString("zh-CN", { timeZone: TIME_ZONE });
}

function toast(message, isError = false) {
  refs.toast.textContent = message;
  refs.toast.classList.add("show");
  refs.toast.classList.toggle("error", isError);
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => refs.toast.classList.remove("show"), 1800);
}
