from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from proxmoxer import ProxmoxAPI
from dotenv import load_dotenv
import time as _time
import os

load_dotenv()

app = FastAPI(title="Proxmox Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PROXMOX_HOST        = os.getenv("PROXMOX_HOST")
PROXMOX_USER        = os.getenv("PROXMOX_USER")
PROXMOX_PASS        = os.getenv("PROXMOX_PASS",        "")
PROXMOX_TOKEN_NAME  = os.getenv("PROXMOX_TOKEN_NAME",  "")
PROXMOX_TOKEN_VALUE = os.getenv("PROXMOX_TOKEN_VALUE", "")

if not PROXMOX_HOST or not PROXMOX_USER:
    raise RuntimeError("Brak PROXMOX_HOST lub PROXMOX_USER w zmiennych środowiskowych. Skonfiguruj plik .env")

def px():
    if PROXMOX_TOKEN_NAME and PROXMOX_TOKEN_VALUE:
        return ProxmoxAPI(PROXMOX_HOST, user=PROXMOX_USER,
                          token_name=PROXMOX_TOKEN_NAME,
                          token_value=PROXMOX_TOKEN_VALUE,
                          verify_ssl=False, timeout=15)
    return ProxmoxAPI(PROXMOX_HOST, user=PROXMOX_USER, password=PROXMOX_PASS,
                      verify_ssl=False, timeout=15)

# ── Version ──────────────────────────────────────────────────────────────────
@app.get("/api/version")
def get_version():
    return px().version.get()

# ── Cluster ───────────────────────────────────────────────────────────────────
@app.get("/api/cluster/status")
def get_cluster_status():
    try:
        return px().cluster.status.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/cluster/resources")
def get_resources():
    return px().cluster.resources.get()

@app.get("/api/cluster/tasks")
def get_cluster_tasks():
    try:
        return px().cluster.tasks.get()
    except Exception:
        return []

# ── Nodes ─────────────────────────────────────────────────────────────────────
@app.get("/api/nodes")
def get_nodes():
    p = px()
    result = []
    for node in p.nodes.get():
        n = node.copy()
        name = n["node"]
        try:
            s = p.nodes(name).status.get()
            n["cpu_usage"]  = round(s.get("cpu", 0) * 100, 1)
            n["mem_used"]   = s.get("memory", {}).get("used", 0)
            n["mem_total"]  = s.get("memory", {}).get("total", 1)
            n["mem_pct"]    = round(n["mem_used"] / n["mem_total"] * 100, 1)
            n["uptime"]     = s.get("uptime", 0)
            n["loadavg"]    = s.get("loadavg", [])
            n["kversion"]   = s.get("kversion", "")
            n["cpuinfo"]    = s.get("cpuinfo", {})
            disk = s.get("rootfs", {})
            n["disk_used"]  = disk.get("used", 0)
            n["disk_total"] = disk.get("total", 1)
            n["disk_pct"]   = round(n["disk_used"] / n["disk_total"] * 100, 1)
            n["swap_used"]  = s.get("swap", {}).get("used", 0)
            n["swap_total"] = s.get("swap", {}).get("total", 1)
            n["swap_pct"]   = round(n["swap_used"] / max(n["swap_total"], 1) * 100, 1)
            n["ksm"]        = s.get("ksm", {})
            n["pveversion"] = s.get("pveversion", "")
        except Exception as e:
            n["error"] = str(e)
        result.append(n)
    return result

@app.get("/api/nodes/{node}/network")
def get_network(node: str):
    try:
        return px().nodes(node).network.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/disks/list")
def get_disks(node: str):
    try:
        return px().nodes(node).disks.list.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/storage")
def get_storage(node: str):
    return px().nodes(node).storage.get()

@app.get("/api/nodes/{node}/services")
def get_services(node: str):
    try:
        return px().nodes(node).services.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/certificates")
def get_certs(node: str):
    try:
        return px().nodes(node).certificates.info.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/dns")
def get_dns(node: str):
    try:
        return px().nodes(node).dns.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/time")
def get_time(node: str):
    try:
        return px().nodes(node).time.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/logs")
def get_logs(node: str, limit: int = 200):
    try:
        return px().nodes(node).tasks.get(limit=limit)
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/rrddata")
def get_node_rrd(node: str, start: int = None, end: int = None):
    now = int(_time.time())
    end   = end   or now
    start = start or now - 3600
    span  = end - start
    if   span <= 3*3600:      tf = "hour"
    elif span <= 3*86400:     tf = "day"
    elif span <= 3*7*86400:   tf = "week"
    elif span <= 3*30*86400:  tf = "month"
    else:                     tf = "year"
    try:
        data = px().nodes(node).rrddata.get(timeframe=tf, cf="AVERAGE")
        filtered = [d for d in data if d.get("time") and start <= d["time"] <= end]
        return filtered if filtered else data[-200:]
    except Exception as e:
        raise HTTPException(500, str(e))

# ── VMs & Containers ──────────────────────────────────────────────────────────
@app.get("/api/nodes/{node}/vms")
def get_vms(node: str):
    p = px()
    vms  = p.nodes(node).qemu.get()
    ctrs = p.nodes(node).lxc.get()
    for v in vms:  v["type"] = "qemu"
    for c in ctrs: c["type"] = "lxc"
    return sorted(vms + ctrs, key=lambda x: x.get("vmid", 0))

@app.get("/api/vm/{node}/{vmtype}/{vmid}/config")
def get_vm_config(node: str, vmtype: str, vmid: int):
    try:
        ep = px().nodes(node).qemu(vmid) if vmtype == "qemu" else px().nodes(node).lxc(vmid)
        return ep.config.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/vm/{node}/{vmtype}/{vmid}/status")
def get_vm_status(node: str, vmtype: str, vmid: int):
    try:
        ep = px().nodes(node).qemu(vmid) if vmtype == "qemu" else px().nodes(node).lxc(vmid)
        return ep.status.current.get()
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/vm/{node}/{vmtype}/{vmid}/rrddata")
def get_vm_rrd(node: str, vmtype: str, vmid: int, start: int = None, end: int = None):
    now = int(_time.time())
    end   = end   or now
    start = start or now - 3600
    span  = end - start
    if   span <= 3*3600:     tf = "hour"
    elif span <= 3*86400:    tf = "day"
    elif span <= 3*7*86400:  tf = "week"
    elif span <= 3*30*86400: tf = "month"
    else:                    tf = "year"
    try:
        ep = px().nodes(node).qemu(vmid) if vmtype == "qemu" else px().nodes(node).lxc(vmid)
        data = ep.rrddata.get(timeframe=tf, cf="AVERAGE")
        filtered = [d for d in data if d.get("time") and start <= d["time"] <= end]
        return filtered if filtered else data[-200:]
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/api/nodes/{node}/backups")
def get_backups(node: str):
    try:
        storage_list = px().nodes(node).storage.get()
        backups = []
        for s in storage_list:
            if "backup" in s.get("content", ""):
                try:
                    items = px().nodes(node).storage(s["storage"]).content.get()
                    for item in items:
                        if item.get("content") == "backup":
                            item["storage"] = s["storage"]
                            backups.append(item)
                except Exception:
                    pass
        return sorted(backups, key=lambda x: x.get("ctime", 0), reverse=True)
    except Exception as e:
        raise HTTPException(500, str(e))

app.mount("/", StaticFiles(directory="static", html=True), name="static")
