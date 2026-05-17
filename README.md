# ComfyUI Antigravity MCP

A Model Context Protocol (MCP) server that enables agentic AI coding assistants (like Antigravity) to natively dispatch complex Image-to-Video generation jobs to a headless ComfyUI render node.

## Features
- Dynamically injects text prompts into `HyVideo` nodes.
- Uploads locally generated Start Frames to the remote ComfyUI server via REST API.
- Dispatches GPU rendering jobs to remote nodes asynchronously.

## Configuration
Provide the following environment variables to the MCP configuration:
- `COMFYUI_URL`: The HTTP endpoint of the ComfyUI server (e.g., `http://10.10.10.204:8188`)
- `COMFYUI_WORKFLOW_PATH`: The absolute path to the API-format `workflow.json` on the client machine.
