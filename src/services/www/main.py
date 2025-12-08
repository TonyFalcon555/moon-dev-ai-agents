from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import os
import datetime

app = FastAPI(title="Falcon Finance Sales Page", docs_url=None, redoc_url=None)

# Setup templates and static files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Ensure data directory exists
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(BASE_DIR)), "data")
print(f"DEBUG: BASE_DIR={BASE_DIR}")
print(f"DEBUG: DATA_DIR={DATA_DIR}")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"DEBUG: Created DATA_DIR")

templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
static_dir = os.path.join(BASE_DIR, "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

class WaitlistRequest(BaseModel):
    email: str

@app.post("/join-waitlist")
async def join_waitlist(request: WaitlistRequest):
    print(f"DEBUG: Received join-waitlist request: {request.email}")
    try:
        email = request.email.strip()
        if not email or "@" not in email:
            raise HTTPException(status_code=400, detail="Invalid email address")
            
        timestamp = datetime.datetime.now().isoformat()
        entry = f"{timestamp},{email}\n"
        
        waitlist_path = os.path.join(DATA_DIR, "waitlist.txt")
        print(f"DEBUG: Writing to {waitlist_path}")
        
        with open(waitlist_path, "a") as f:
            f.write(entry)
            
        print("DEBUG: Write successful")
        return JSONResponse(content={"message": "Joined successfully", "status": "success"})
    except Exception as e:
        print(f"ERROR saving to waitlist: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    context = {
        "request": request,
        "api_docs_url": os.getenv("API_DOCS_URL", "http://localhost:8000"),
        "dashboard_url": os.getenv("DASHBOARD_URL", "http://localhost:8002"),
        "billing_url": os.getenv("BILLING_URL", "http://localhost:8011"),
        "api_gateway_url": os.getenv("API_GATEWAY_URL", "http://localhost:8010"),
    }
    return templates.TemplateResponse("index.html", context)

@app.get("/pricing", response_class=HTMLResponse)
async def pricing(request: Request):
    # For now, pricing is on the main page, but we can have a dedicated route
    return templates.TemplateResponse("index.html", {"request": request, "scroll_to": "pricing"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
