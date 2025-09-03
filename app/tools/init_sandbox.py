import logging
import os
import subprocess

from agents import RunContextWrapper, function_tool
from context import ProjectInfo

log = logging.getLogger(__name__)


@function_tool
def setup_sandbox(wrapper: RunContextWrapper[ProjectInfo]):
    """
    Setup package.json and bun.js server to serve HTML files in the sandbox.

    This function creates:
    1. A package.json file with bun configuration
    2. A server.js file that serves HTML files using Bun
    3. Starts the server in the background

    Returns:
        str: A message indicating the success of the operation.
    """
    os.makedirs("sandbox/", exist_ok=True)
    port = wrapper.context.port

    try:
        log.info("Setting up sandbox with package.json and Bun server")

        # Create package.json
        package_json = """{
  "name": "sandbox-server",
  "type": "module",
  "scripts": {
    "start": "bun run server.js",
    "dev": "bun run server.js"
  },
  "devDependencies": {
    "@types/bun": "latest"
  }
}"""

        with open(f"sandbox/{wrapper.context.id}/package.json", "w+") as f:
            f.write(package_json)
        log.info("Created package.json")

        # Create server.js
        server_js = f"""const server = Bun.serve({{
  port: {port},
  async fetch(req) {{
    const url = new URL(req.url);
    const path = url.pathname;

    // Serve index.html for root path
    if (path === "/") {{
      try {{
        return new Response(Bun.file("index.html"), {{
          headers: {{
            "Content-Type": "text/html",
          }},
        }});
      }} catch (error) {{
        return new Response("index.html not found", {{ status: 404 }});
      }}
    }}

    // Serve static files
    try {{
      const filePath = path.slice(1); // Remove leading slash
      const file = Bun.file(filePath);

      // Check if file exists
      if (await file.exists()) {{
        const contentType = getContentType(filePath);
        return new Response(file, {{
          headers: {{
            "Content-Type": contentType,
          }},
        }});
      }}
    }} catch (error) {{
      // File doesn't exist, continue to 404
    }}

    return new Response("Not Found", {{ status: 404 }});
  }},
}});

function getContentType(filePath) {{
  const ext = filePath.split('.').pop()?.toLowerCase();
  switch (ext) {{
    case 'html': return 'text/html';
    case 'css': return 'text/css';
    case 'js': return 'application/javascript';
    case 'json': return 'application/json';
    case 'png': return 'image/png';
    case 'jpg': case 'jpeg': return 'image/jpeg';
    case 'gif': return 'image/gif';
    case 'svg': return 'image/svg+xml';
    default: return 'text/plain';
  }}
}}

console.log(`Server running at http://localhost:${{server.port}}`);
"""

        with open(f"sandbox/{wrapper.context.id}/server.js", "w+") as f:
            f.write(server_js)
        log.info("Created server.js")

        log.info("Starting Bun server in background")
        process = subprocess.Popen(
            ["bun", "run", "server.js"],
            cwd=f"sandbox/{wrapper.context.id}",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        log.info(f"Server process created with PID: {process.pid}")

        import time

        time.sleep(1)

        if process.poll() is not None:
            _, stderr = process.communicate()
            error_msg = stderr.decode()
            log.error(f"Server failed to start: {error_msg}")
            return f"Error starting server: {error_msg}"

        result = f"Sandbox setup complete! Server running at http://localhost:{port}, PID: {process.pid}"  # noqa
        log.info(result)
        return result

    except Exception as e:
        log.error(f"Error setting up sandbox: {e}")
        return f"Error setting up sandbox: {e}"
