# IT资产综合管理平台

这是一个前后端分离的 IT 资产综合管理平台示例，后端使用 FastAPI + SQLite，前端使用玻璃液态（Glassmorphism）风格页面。

## 功能模块

- 概览
- 资产管理
- IPAM 管理
- 配置备份
- 网络拓扑
- 日志中心
- 系统设置

> 所有时间均按北京时间（Asia/Shanghai）展示与存储。
> 前端已采用侧边导航与玻璃液态主题，并为各业务模块提供完整新增/编辑/删除能力（日志支持新增、删除与清空）。

## 目录结构

- `backend/` FastAPI API 服务
- `frontend/` 静态前端页面

## 启动后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

默认 API 地址为 `http://localhost:8000`，数据库文件为 `backend/assets.db`。

## 启动前端

```bash
cd frontend
python -m http.server 5173
```

浏览器打开 `http://localhost:5173` 即可访问前端页面。

> 如需调整 API 地址，可在浏览器控制台执行 `window.API_BASE_URL = 'http://localhost:8000/api'` 后刷新页面。
