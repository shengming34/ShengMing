from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = os.getenv("ASSET_DB_PATH", os.path.join(os.path.dirname(__file__), "assets.db"))
BEIJING_TZ = ZoneInfo("Asia/Shanghai")

app = FastAPI(title="IT资产综合管理平台 API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("FRONTEND_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AssetBase(BaseModel):
    name: str = Field(..., example="设计师笔记本")
    category: str = Field(..., example="电脑")
    owner: str = Field(..., example="产品部")
    status: str = Field(..., example="在用")
    location: str = Field(..., example="上海-11F")
    serial_number: Optional[str] = Field(None, example="SN-2024-001")
    purchase_date: Optional[str] = Field(None, example="2024-04-01")
    notes: Optional[str] = Field(None, example="性能良好")


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    location: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[str] = None
    notes: Optional[str] = None


class AssetOut(AssetBase):
    id: int
    updated_at: str


class IpamBase(BaseModel):
    ip_address: str = Field(..., example="10.10.10.8")
    subnet: str = Field(..., example="10.10.10.0/24")
    owner: str = Field(..., example="网络组")
    status: str = Field(..., example="已分配")
    device: str = Field(..., example="核心交换机")
    notes: Optional[str] = Field(None, example="三层网关")


class IpamCreate(IpamBase):
    pass


class IpamUpdate(BaseModel):
    ip_address: Optional[str] = None
    subnet: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    device: Optional[str] = None
    notes: Optional[str] = None


class IpamOut(IpamBase):
    id: int
    updated_at: str


class BackupBase(BaseModel):
    device: str = Field(..., example="防火墙-FW01")
    config_name: str = Field(..., example="fw01-2024-09-01.conf")
    status: str = Field(..., example="成功")
    backup_time: Optional[str] = Field(None, example="2024-09-01 10:00:00")
    operator: str = Field(..., example="系统")
    notes: Optional[str] = Field(None, example="自动备份")


class BackupCreate(BackupBase):
    pass


class BackupUpdate(BaseModel):
    device: Optional[str] = None
    config_name: Optional[str] = None
    status: Optional[str] = None
    backup_time: Optional[str] = None
    operator: Optional[str] = None
    notes: Optional[str] = None


class BackupOut(BackupBase):
    id: int
    updated_at: str


class TopologyNodeBase(BaseModel):
    name: str = Field(..., example="核心交换机")
    node_type: str = Field(..., example="交换机")
    status: str = Field(..., example="在线")
    location: str = Field(..., example="机房-A区")


class TopologyNodeCreate(TopologyNodeBase):
    pass


class TopologyNodeUpdate(BaseModel):
    name: Optional[str] = None
    node_type: Optional[str] = None
    status: Optional[str] = None
    location: Optional[str] = None


class TopologyNodeOut(TopologyNodeBase):
    id: int
    updated_at: str


class TopologyLinkBase(BaseModel):
    source: str = Field(..., example="核心交换机")
    target: str = Field(..., example="接入交换机-01")
    link_type: str = Field(..., example="万兆")
    bandwidth: str = Field(..., example="10Gbps")
    status: str = Field(..., example="正常")


class TopologyLinkCreate(TopologyLinkBase):
    pass


class TopologyLinkUpdate(BaseModel):
    source: Optional[str] = None
    target: Optional[str] = None
    link_type: Optional[str] = None
    bandwidth: Optional[str] = None
    status: Optional[str] = None


class TopologyLinkOut(TopologyLinkBase):
    id: int
    updated_at: str


class LogBase(BaseModel):
    module: str = Field(..., example="资产管理")
    level: str = Field(..., example="信息")
    message: str = Field(..., example="新增资产：设计师笔记本")


class LogCreate(LogBase):
    pass


class LogOut(LogBase):
    id: int
    created_at: str


class SystemSettingUpdate(BaseModel):
    platform_name: Optional[str] = None
    timezone: Optional[str] = None
    maintenance_window: Optional[str] = None
    contact: Optional[str] = None


class SystemSettingOut(BaseModel):
    platform_name: str
    timezone: str
    maintenance_window: str
    contact: str
    updated_at: str


@contextmanager
def get_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def now_beijing_iso() -> str:
    return datetime.now(BEIJING_TZ).isoformat()


@app.on_event("startup")
def init_db() -> None:
    with get_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                owner TEXT NOT NULL,
                status TEXT NOT NULL,
                location TEXT NOT NULL,
                serial_number TEXT,
                purchase_date TEXT,
                notes TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS ipam_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                subnet TEXT NOT NULL,
                owner TEXT NOT NULL,
                status TEXT NOT NULL,
                device TEXT NOT NULL,
                notes TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS backups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device TEXT NOT NULL,
                config_name TEXT NOT NULL,
                status TEXT NOT NULL,
                backup_time TEXT,
                operator TEXT NOT NULL,
                notes TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS topology_nodes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                node_type TEXT NOT NULL,
                status TEXT NOT NULL,
                location TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS topology_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                target TEXT NOT NULL,
                link_type TEXT NOT NULL,
                bandwidth TEXT NOT NULL,
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                platform_name TEXT NOT NULL,
                timezone TEXT NOT NULL,
                maintenance_window TEXT NOT NULL,
                contact TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        existing = connection.execute("SELECT id FROM system_settings WHERE id = 1").fetchone()
        if not existing:
            connection.execute(
                """
                INSERT INTO system_settings (id, platform_name, timezone, maintenance_window, contact, updated_at)
                VALUES (1, ?, ?, ?, ?, ?)
                """,
                (
                    "IT资产综合管理平台",
                    "Asia/Shanghai",
                    "每周日 02:00-03:00",
                    "ops@example.com",
                    now_beijing_iso(),
                ),
            )
        connection.commit()


@app.get("/api/health")
def health_check() -> Dict[str, str]:
    return {"status": "ok", "timestamp": now_beijing_iso()}


def row_to_payload(row: sqlite3.Row) -> Dict[str, Any]:
    return dict(row)


@app.get("/api/overview")
def overview() -> Dict[str, Any]:
    with get_db() as connection:
        asset_count = connection.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
        ipam_count = connection.execute("SELECT COUNT(*) FROM ipam_records").fetchone()[0]
        backup_count = connection.execute("SELECT COUNT(*) FROM backups").fetchone()[0]
        node_count = connection.execute("SELECT COUNT(*) FROM topology_nodes").fetchone()[0]
        link_count = connection.execute("SELECT COUNT(*) FROM topology_links").fetchone()[0]
        log_count = connection.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        recent_logs = connection.execute(
            "SELECT * FROM logs ORDER BY id DESC LIMIT 5"
        ).fetchall()

    return {
        "timestamp": now_beijing_iso(),
        "counts": {
            "assets": asset_count,
            "ipam": ipam_count,
            "backups": backup_count,
            "topology_nodes": node_count,
            "topology_links": link_count,
            "logs": log_count,
        },
        "recent_logs": [row_to_payload(row) for row in recent_logs],
    }


@app.get("/api/assets", response_model=List[AssetOut])
def list_assets() -> List[AssetOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM assets ORDER BY id DESC").fetchall()
    return [AssetOut(**row_to_payload(row)) for row in rows]


@app.get("/api/assets/{asset_id}", response_model=AssetOut)
def get_asset(asset_id: int) -> AssetOut:
    with get_db() as connection:
        row = connection.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="资产不存在")

    return AssetOut(**row_to_payload(row))


@app.post("/api/assets", response_model=AssetOut, status_code=201)
def create_asset(asset: AssetCreate) -> AssetOut:
    updated_at = now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO assets
            (name, category, owner, status, location, serial_number, purchase_date, notes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                asset.name,
                asset.category,
                asset.owner,
                asset.status,
                asset.location,
                asset.serial_number,
                asset.purchase_date,
                asset.notes,
                updated_at,
            ),
        )
        connection.commit()
        asset_id = cursor.lastrowid

    return get_asset(asset_id)


@app.put("/api/assets/{asset_id}", response_model=AssetOut)
def update_asset(asset_id: int, payload: AssetUpdate) -> AssetOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [asset_id]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE assets SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="资产不存在")

    return get_asset(asset_id)


@app.delete("/api/assets/{asset_id}")
def delete_asset(asset_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM assets WHERE id = ?", (asset_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="资产不存在")

    return {"status": "deleted"}


@app.get("/api/ipam", response_model=List[IpamOut])
def list_ipam() -> List[IpamOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM ipam_records ORDER BY id DESC").fetchall()
    return [IpamOut(**row_to_payload(row)) for row in rows]


@app.post("/api/ipam", response_model=IpamOut, status_code=201)
def create_ipam(record: IpamCreate) -> IpamOut:
    updated_at = now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO ipam_records
            (ip_address, subnet, owner, status, device, notes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.ip_address,
                record.subnet,
                record.owner,
                record.status,
                record.device,
                record.notes,
                updated_at,
            ),
        )
        connection.commit()
        record_id = cursor.lastrowid

    row = get_db_record("ipam_records", record_id)
    return IpamOut(**row_to_payload(row))


@app.put("/api/ipam/{record_id}", response_model=IpamOut)
def update_ipam(record_id: int, payload: IpamUpdate) -> IpamOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [record_id]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE ipam_records SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="IP记录不存在")

    row = get_db_record("ipam_records", record_id)
    return IpamOut(**row_to_payload(row))


@app.delete("/api/ipam/{record_id}")
def delete_ipam(record_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM ipam_records WHERE id = ?", (record_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="IP记录不存在")

    return {"status": "deleted"}


@app.get("/api/backups", response_model=List[BackupOut])
def list_backups() -> List[BackupOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM backups ORDER BY id DESC").fetchall()
    return [BackupOut(**row_to_payload(row)) for row in rows]


@app.post("/api/backups", response_model=BackupOut, status_code=201)
def create_backup(backup: BackupCreate) -> BackupOut:
    updated_at = now_beijing_iso()
    backup_time = backup.backup_time or now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO backups
            (device, config_name, status, backup_time, operator, notes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                backup.device,
                backup.config_name,
                backup.status,
                backup_time,
                backup.operator,
                backup.notes,
                updated_at,
            ),
        )
        connection.commit()
        backup_id = cursor.lastrowid

    row = get_db_record("backups", backup_id)
    return BackupOut(**row_to_payload(row))


@app.put("/api/backups/{backup_id}", response_model=BackupOut)
def update_backup(backup_id: int, payload: BackupUpdate) -> BackupOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [backup_id]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE backups SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="备份记录不存在")

    row = get_db_record("backups", backup_id)
    return BackupOut(**row_to_payload(row))


@app.delete("/api/backups/{backup_id}")
def delete_backup(backup_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM backups WHERE id = ?", (backup_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="备份记录不存在")

    return {"status": "deleted"}


@app.get("/api/topology/nodes", response_model=List[TopologyNodeOut])
def list_topology_nodes() -> List[TopologyNodeOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM topology_nodes ORDER BY id DESC").fetchall()
    return [TopologyNodeOut(**row_to_payload(row)) for row in rows]


@app.post("/api/topology/nodes", response_model=TopologyNodeOut, status_code=201)
def create_topology_node(node: TopologyNodeCreate) -> TopologyNodeOut:
    updated_at = now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO topology_nodes
            (name, node_type, status, location, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                node.name,
                node.node_type,
                node.status,
                node.location,
                updated_at,
            ),
        )
        connection.commit()
        node_id = cursor.lastrowid

    row = get_db_record("topology_nodes", node_id)
    return TopologyNodeOut(**row_to_payload(row))


@app.put("/api/topology/nodes/{node_id}", response_model=TopologyNodeOut)
def update_topology_node(node_id: int, payload: TopologyNodeUpdate) -> TopologyNodeOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [node_id]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE topology_nodes SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="节点不存在")

    row = get_db_record("topology_nodes", node_id)
    return TopologyNodeOut(**row_to_payload(row))


@app.delete("/api/topology/nodes/{node_id}")
def delete_topology_node(node_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM topology_nodes WHERE id = ?", (node_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="节点不存在")

    return {"status": "deleted"}


@app.get("/api/topology/links", response_model=List[TopologyLinkOut])
def list_topology_links() -> List[TopologyLinkOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM topology_links ORDER BY id DESC").fetchall()
    return [TopologyLinkOut(**row_to_payload(row)) for row in rows]


@app.post("/api/topology/links", response_model=TopologyLinkOut, status_code=201)
def create_topology_link(link: TopologyLinkCreate) -> TopologyLinkOut:
    updated_at = now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO topology_links
            (source, target, link_type, bandwidth, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                link.source,
                link.target,
                link.link_type,
                link.bandwidth,
                link.status,
                updated_at,
            ),
        )
        connection.commit()
        link_id = cursor.lastrowid

    row = get_db_record("topology_links", link_id)
    return TopologyLinkOut(**row_to_payload(row))


@app.put("/api/topology/links/{link_id}", response_model=TopologyLinkOut)
def update_topology_link(link_id: int, payload: TopologyLinkUpdate) -> TopologyLinkOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [link_id]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE topology_links SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="链路不存在")

    row = get_db_record("topology_links", link_id)
    return TopologyLinkOut(**row_to_payload(row))


@app.delete("/api/topology/links/{link_id}")
def delete_topology_link(link_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM topology_links WHERE id = ?", (link_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="链路不存在")

    return {"status": "deleted"}


@app.get("/api/logs", response_model=List[LogOut])
def list_logs() -> List[LogOut]:
    with get_db() as connection:
        rows = connection.execute("SELECT * FROM logs ORDER BY id DESC").fetchall()
    return [LogOut(**row_to_payload(row)) for row in rows]


@app.post("/api/logs", response_model=LogOut, status_code=201)
def create_log(log: LogCreate) -> LogOut:
    created_at = now_beijing_iso()
    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO logs (module, level, message, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (log.module, log.level, log.message, created_at),
        )
        connection.commit()
        log_id = cursor.lastrowid

    row = get_db_record("logs", log_id)
    return LogOut(**row_to_payload(row))




@app.delete("/api/logs/{log_id}")
def delete_log(log_id: int) -> Dict[str, str]:
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM logs WHERE id = ?", (log_id,))
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="日志不存在")

    return {"status": "deleted"}


@app.delete("/api/logs")
def clear_logs() -> Dict[str, str]:
    with get_db() as connection:
        connection.execute("DELETE FROM logs")
        connection.commit()

    return {"status": "cleared"}

@app.get("/api/system", response_model=SystemSettingOut)
def get_system() -> SystemSettingOut:
    with get_db() as connection:
        row = connection.execute("SELECT * FROM system_settings WHERE id = 1").fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="系统配置不存在")

    return SystemSettingOut(**row_to_payload(row))


@app.put("/api/system", response_model=SystemSettingOut)
def update_system(payload: SystemSettingUpdate) -> SystemSettingOut:
    fields = {key: value for key, value in payload.dict().items() if value is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="未提供更新字段")

    fields["updated_at"] = now_beijing_iso()
    set_clause = ", ".join([f"{key} = ?" for key in fields])
    values = list(fields.values()) + [1]

    with get_db() as connection:
        cursor = connection.execute(
            f"UPDATE system_settings SET {set_clause} WHERE id = ?", values
        )
        connection.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="系统配置不存在")

    return get_system()


def get_db_record(table: str, record_id: int) -> sqlite3.Row:
    with get_db() as connection:
        row = connection.execute(
            f"SELECT * FROM {table} WHERE id = ?", (record_id,)
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="记录不存在")
    return row
