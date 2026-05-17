from mcp.server.fastmcp import FastMCP
import requests
import json
import os

mcp = FastMCP("ComfyUI Dispatcher")

# Sanitized configuration using environment variables
COMFYUI_URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
WORKFLOW_PATH = os.environ.get("COMFYUI_WORKFLOW_PATH", "./workflow.json")

@mcp.tool()
def dispatch_render(prompt: str, image_path: str = None) -> str:
    """Dispatches a rendering job to the remote Ubuntu RTX 3090 machine via ComfyUI API.
    
    Args:
        prompt: The visual and motion prompt to animate.
        image_path: Optional path to the Start Frame image. If None, it will do pure Text-to-Video.
    """
    if not os.path.exists(WORKFLOW_PATH):
        return f"Error: {WORKFLOW_PATH} not found."
        
    try:
        with open(WORKFLOW_PATH, 'r', encoding='utf-8') as f:
            workflow = json.load(f)
    except Exception as e:
        return f"Error loading workflow: {str(e)}"
        
    # Inject text prompt
    if "77" in workflow and "inputs" in workflow["77"]:
        workflow["77"]["inputs"]["prompt"] = prompt
    else:
        return "Error: Could not find Node 77 (HyVideoI2VEncode) in workflow JSON."
        
    # Upload and inject image if provided
    if image_path:
        if not os.path.exists(image_path):
            return f"Error: image_path '{image_path}' not found."
            
        try:
            with open(image_path, "rb") as img_file:
                files = {"image": ("start_frame.png", img_file, "image/png")}
                data = {"overwrite": "true"}
                upload_res = requests.post(f"{COMFYUI_URL}/upload/image", files=files, data=data, timeout=10)
                
            if upload_res.status_code != 200:
                return f"Image upload failed: {upload_res.status_code} - {upload_res.text}"
                
            upload_data = upload_res.json()
            image_name = upload_data.get("name")
            
            if "72" in workflow and "inputs" in workflow["72"]:
                workflow["72"]["inputs"]["image"] = image_name
            else:
                return "Error: Could not find Node 72 (LoadImage) in workflow JSON."
                
        except Exception as e:
            return f"Error uploading image: {str(e)}"
    
    # Dispatch the job
    payload = {"prompt": workflow}
    try:
        response = requests.post(f"{COMFYUI_URL}/prompt", json=payload, timeout=10)
        if response.status_code != 200:
            return f"Failed to dispatch. Status: {response.status_code}, Response: {response.text}"
            
        data = response.json()
        prompt_id = data.get("prompt_id")
        return f"Job successfully dispatched! Prompt ID: {prompt_id}. The Ubuntu node is now rendering."
        
    except requests.exceptions.RequestException as e:
        return f"Network error connecting to ComfyUI at {COMFYUI_URL}: {str(e)}"

if __name__ == "__main__":
    mcp.run()
