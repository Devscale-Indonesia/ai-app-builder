import logging
import socket

import psutil
import requests
from agents import RunContextWrapper, function_tool
from context import ProjectInfo

log = logging.getLogger(__name__)


@function_tool
def check_server(wrapper: RunContextWrapper[ProjectInfo]):
    """
    Check if a server is running on the specified port.

    Args:
        port: Port number to check (default: 3000)

    Returns:
        Status information about the server on the specified port
    """

    port = wrapper.context.port

    try:
        log.info(f"Checking server on port {port}")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(("localhost", port))
        sock.close()

        port_open = result == 0
        log.info(f"Port {port} open status: {port_open}")

        if not port_open:
            log.info(f"No server running on port {port}")
            return f"No server running on port {port}"

        log.info(f"Testing HTTP responsiveness on port {port}")
        try:
            response = requests.get(f"http://localhost:{port}", timeout=2)
            server_responsive = True
            status_code = response.status_code
            log.info(f"HTTP server responsive with status code: {status_code}")
        except requests.exceptions.RequestException as e:
            log.info(f"HTTP server not responsive: {e}")
            server_responsive = False
            status_code = None

        log.info(f"Finding processes listening on port {port}")
        processes_on_port = []
        for proc in psutil.process_iter(["pid", "name", "cmdline"]):
            try:
                for conn in proc.net_connections():
                    if conn.laddr.port == port and conn.status == psutil.CONN_LISTEN:
                        process_info = {
                            "pid": proc.info["pid"],
                            "name": proc.info["name"],
                            "cmdline": " ".join(proc.info["cmdline"])
                            if proc.info["cmdline"]
                            else "N/A",
                        }
                        processes_on_port.append(process_info)
                        log.info(
                            f"Found process on port {port}: PID {process_info['pid']} ({process_info['name']})"  # noqa
                        )
            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
            ) as e:
                log.debug(f"Error accessing process info: {e}")
                pass

        result_parts = [f"Server is running on port {port}"]
        log.info(f"Building response for port {port} check")

        if server_responsive:
            result_parts.append(f"HTTP server is responsive (status: {status_code})")
        else:
            result_parts.append("Port is open but HTTP server is not responsive")

        if processes_on_port:
            result_parts.append("Processes listening on this port:")
            for proc in processes_on_port:
                result_parts.append(
                    f"  - PID {proc['pid']} ({proc['name']}): {proc['cmdline']}"
                )

        result = "\n".join(result_parts)
        log.info(f"Server check completed for port {port}")
        return result

    except Exception as e:
        log.error(f"Error checking server on port {port}: {e}")
        return f"Error checking server on port {port}: {e}"
