import os
import socket
import time
from urllib.parse import urlparse

import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# Crafty usually uses a self-signed certificate on a home network.
# Keep verification off only for local/private Crafty URLs.
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

CRAFTY_URL = os.environ.get("CRAFTY_URL", "https://localhost:8443").rstrip("/")
CRAFTY_API_TOKEN = os.environ.get("CRAFTY_API_TOKEN", "")
CRAFTY_VERIFY_TLS = os.environ.get("CRAFTY_VERIFY_TLS", "false").lower() == "true"
DEFAULT_VERSION = os.environ.get("CRAFTY_MC_VERSION", "1.21.4")
JOIN_HOST = os.environ.get("MINECRAFT_JOIN_HOST", "")

TYPE_MAP = {
    "Vanilla": "vanilla",
    "Paper": "paper",
    "Fabric": "fabric",
}


class CraftyError(RuntimeError):
    pass


def _headers():
    if not CRAFTY_API_TOKEN:
        raise CraftyError("Set CRAFTY_API_TOKEN before using Crafty.")
    return {
        "Authorization": f"Bearer {CRAFTY_API_TOKEN}",
        "Content-Type": "application/json",
    }


def _request(method, path, payload=None):
    url = f"{CRAFTY_URL}/api/v2{path}"
    response = requests.request(
        method,
        url,
        headers=_headers(),
        json=payload,
        timeout=15,
        verify=CRAFTY_VERIFY_TLS,
    )
    if not response.ok:
        raise CraftyError(f"Crafty {method} {path} failed: {response.status_code} {response.text[:200]}")
    if not response.text:
        return {}
    return response.json()


def _data(response):
    if isinstance(response, dict):
        return response.get("data", response)
    return response


def _server_id(server):
    return server.get("server_id") or server.get("id") or server.get("server_uuid")


def _local_lan_ip():
    try:
        addresses = socket.gethostbyname_ex(socket.gethostname())[2]
        for address in addresses:
            if address and not address.startswith("127.") and not address.startswith("169.254."):
                return address
    except socket.gaierror:
        pass

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route_socket:
            route_socket.connect(("8.8.8.8", 80))
            address = route_socket.getsockname()[0]
            if address and not address.startswith("127.") and not address.startswith("169.254."):
                return address
    except OSError:
        pass

    return socket.gethostname()


def _join_host(server):
    if JOIN_HOST:
        return JOIN_HOST

    host = server.get("server_host") or server.get("host") or server.get("server_ip")
    if host and host not in ("127.0.0.1", "localhost", "0.0.0.0"):
        return host

    crafty_host = urlparse(CRAFTY_URL).hostname
    if crafty_host and crafty_host not in ("127.0.0.1", "localhost"):
        return crafty_host

    return _local_lan_ip()


def _normalize_server(server):
    server_id = _server_id(server)
    status = "created"
    stats = {}
    if server_id:
        try:
            stats = _data(_request("GET", f"/servers/{server_id}/stats"))
            status = "running" if stats.get("running") else "stopped"
        except CraftyError:
            status = "created"

    stats_server = stats.get("server_id", {}) if isinstance(stats, dict) else {}
    monitoring = server.get("minecraft_java_monitoring_data", {})
    port = (
        server.get("server_port")
        or server.get("port")
        or stats_server.get("server_port")
        or stats.get("server_port")
        or monitoring.get("port")
        or 25565
    )
    host = _join_host(server)

    return {
        "id": server_id,
        "name": server.get("server_name") or server.get("name") or "Unnamed Server",
        "type": server.get("server_type") or server.get("type") or "Java",
        "status": status,
        "port": port,
        "join": f"{host}:{port}",
    }


def list_servers():
    data = _data(_request("GET", "/servers"))
    if isinstance(data, dict):
        data = data.get("servers", [])
    return [_normalize_server(server) for server in data]


def _write_eula_file(server_id):
    if not server_id:
        return

    payload = {"path": "eula.txt", "contents": "eula=true", "overwrite": True}
    try:
        _request("PATCH", f"/servers/{server_id}/files", payload)
    except CraftyError:
        _request(
            "PUT",
            f"/servers/{server_id}/files/create",
            {"parent": ".", "name": "eula.txt", "directory": False},
        )
        _request("PATCH", f"/servers/{server_id}/files", payload)


def _write_server_properties_file(server_id, port=None):
    if not server_id:
        return

    properties = "white-list=false\n"
    if port:
        properties += f"server-port={port}\n"

    payload = {
        "path": "server.properties",
        "contents": properties,
        "overwrite": True,
    }
    try:
        _request("PATCH", f"/servers/{server_id}/files", payload)
    except CraftyError:
        _request(
            "PUT",
            f"/servers/{server_id}/files/create",
            {"parent": ".", "name": "server.properties", "directory": False},
        )
        _request("PATCH", f"/servers/{server_id}/files", payload)


def accept_eula(server_id):
    if not server_id:
        raise CraftyError("Crafty did not return an ID for the new server.")
    _write_eula_file(server_id)
    return _request("POST", f"/servers/{server_id}/action/eula")


def _accept_eula_with_retry(server_id, attempts=10, delay=0.5, port=None):
    if not server_id:
        raise CraftyError("Crafty did not return an ID for the new server.")

    last_error = None
    for _ in range(attempts):
        try:
            accept_eula(server_id)
            if port is not None:
                _write_server_properties_file(server_id, port)
            return
        except CraftyError as error:
            last_error = error
            time.sleep(delay)

    raise CraftyError(
        f"Server was created, but the EULA could not be accepted: {last_error}"
    )


def _next_port(existing_servers):
    used_ports = set()
    for server in existing_servers:
        port = (
            server.get("server_port")
            or server.get("port")
            or server.get("minecraft_java_monitoring_data", {}).get("port")
        )
        if port:
            try:
                used_ports.add(int(port))
            except (TypeError, ValueError):
                pass

    port = 25565
    while port in used_ports:
        port += 1
    return port


def create_server(name, server_type, version=None, mem_min=1, mem_max=2):
    crafty_type = TYPE_MAP.get(server_type, server_type.lower())
    existing = _data(_request("GET", "/servers"))
    if isinstance(existing, dict):
        existing = existing.get("servers", [])
    port = _next_port(existing)

    payload = {
        "name": name,
        "monitoring_type": "minecraft_java",
        "minecraft_java_monitoring_data": {
            "host": "127.0.0.1",
            "port": port,
        },
        "create_type": "minecraft_java",
        "minecraft_java_create_data": {
            "create_type": "download_jar",
            "download_jar_create_data": {
                "category": "mc_java_servers",
                "type": crafty_type,
                "version": version or DEFAULT_VERSION,
                "mem_min": mem_min,
                "mem_max": mem_max,
                "server_properties_port": port,
            },
        },
    }

    data = _data(_request("POST", "/servers", payload))
    server_id = None
    if isinstance(data, dict):
        server_id = (
            data.get("new_server_id")
            or data.get("server_id")
            or data.get("id")
        )
        if not server_id:
            server = data.get("server")
            if isinstance(server, dict):
                server_id = (
                    server.get("server_id")
                    or server.get("new_server_id")
                    or server.get("id")
                )

    _accept_eula_with_retry(server_id, port=port)
    return {
        "id": server_id,
        "name": name,
        "type": server_type,
        "status": "created",
        "port": port,
        "join": f"{_join_host({})}:{port}",
    }


def start_server(server_id):
    result = _request("POST", f"/servers/{server_id}/action/start_server")
    time.sleep(1)
    _accept_eula_with_retry(server_id)
    return result


def stop_server(server_id):
    return _request("POST", f"/servers/{server_id}/action/stop_server")


def _is_running(server_id):
    try:
        stats = _data(_request("GET", f"/servers/{server_id}/stats"))
        return bool(stats.get("running"))
    except CraftyError:
        return False


def delete_server(server_id):
    if _is_running(server_id):
        stop_server(server_id)
        for _ in range(30):
            if not _is_running(server_id):
                break
            time.sleep(1)
        else:
            raise CraftyError("Server did not stop, so it was not deleted.")

    return _request("DELETE", f"/servers/{server_id}")
