import os
from typing import List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="AI Travel Assistant API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class TripRequest(BaseModel):
    destination: str
    days: int = 3
    budget: str = "Moderate"
    interests: List[str] = ["Culture", "Food"]
    travelers: int = 2
    notes: Optional[str] = ""

class ChatRequest(BaseModel):
    message: str
    destination: Optional[str] = None
    preferences: Optional[List[str]] = []

DESTINATIONS = [
    {"name":"Kyoto, Japan","tag":"Culture • Temples • Food","price":"$1,250","rating":"4.9","description":"Quiet lanes, ancient shrines and unforgettable food.","image":"https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=900"},
    {"name":"Amalfi Coast, Italy","tag":"Coast • Romance • Cuisine","price":"$1,680","rating":"4.8","description":"Colorful cliffside villages and sparkling Mediterranean views.","image":"https://images.unsplash.com/photo-1533587851505-d119e13fa0d7?w=900"},
    {"name":"Bali, Indonesia","tag":"Nature • Wellness • Beaches","price":"$890","rating":"4.9","description":"Lush rice terraces, beaches and restorative escapes.","image":"https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=900"},
    {"name":"Banff, Canada","tag":"Mountains • Adventure • Lakes","price":"$1,420","rating":"4.9","description":"Turquoise lakes and dramatic mountain trails.","image":"https://images.unsplash.com/photo-1503614472-8c93d56cd6b0?w=900"},
]
@app.get("/")
def health():
    return {"status":"online","service":"AI Travel Assistant API"}

@app.get("/api/destinations")
def destinations():
    return DESTINATIONS

@app.post("/api/plan")
def create_plan(req: TripRequest):
    # Optional OpenAI integration; app remains usable without an API key.
    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            prompt = f"Create a practical {req.days}-day travel itinerary for {req.destination}. Budget: {req.budget}. Travelers: {req.travelers}. Interests: {', '.join(req.interests)}. Notes: {req.notes}. Return concise JSON with title, summary, days (array of day, theme, activities array of time and activity), tips."
            response = client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"), messages=[{"role":"user","content":prompt}], response_format={"type":"json_object"})
            import json
            return json.loads(response.choices[0].message.content)
        except Exception:
            pass
    days = []
    templates = [
        ("Arrival & local discovery", ["Check in and explore the neighborhood", "Visit a signature landmark", "Enjoy a local dinner experience"]),
        ("Culture & hidden gems", ["Start with a relaxed local breakfast", "Explore museums, markets or historic streets", "Discover a lesser-known local spot"]),
        ("Nature & memorable moments", ["Visit a scenic viewpoint or outdoor attraction", "Enjoy a food or cultural experience", "Sunset walk and relaxed evening"]),
        ("Slow travel day", ["Take a slow morning", "Choose an activity based on your interests", "Explore a recommended local restaurant"]),
        ("Local favorites", ["Visit a popular local attraction early", "Explore independent shops and cafes", "Enjoy a memorable evening experience"]),
    ]
    for i in range(req.days):
        theme, activities = templates[i % len(templates)]
        days.append({"day":i+1,"theme":theme,"activities":[{"time":t,"activity":a} for t,a in zip(["09:00 AM","01:00 PM","06:30 PM"],activities)]})
    return {"title":f"{req.days} days in {req.destination}","summary":f"A {req.budget.lower()}-budget trip designed for {req.travelers} traveler(s), focused on {', '.join(req.interests).lower()}. Adjust the plan as you go.","days":days,"tips":["Book popular attractions ahead where possible.","Keep one flexible slot each day for spontaneous discoveries.","Check local transport and opening hours before setting out."]}

@app.post("/api/chat")
def chat(req: ChatRequest):
    msg = req.message.lower()
    if any(x in msg for x in ["budget","cheap","cost"]):
        answer = "To keep costs down, travel in the shoulder season, use public transport, choose locally loved eateries and group nearby attractions together."
    elif any(x in msg for x in ["food","eat","restaurant"]):
        answer = "I’d build in a local food market, one signature regional dish and a neighborhood restaurant away from the busiest tourist streets."
    elif any(x in msg for x in ["hotel","stay","area"]):
        answer = "Choose a central, walkable neighborhood near public transport. It usually saves time and reduces daily travel costs."
    else:
        answer = f"For {req.destination or 'your trip'}, I recommend balancing one must-see attraction with a local experience and some unplanned time. Tell me your budget or interests and I’ll refine the suggestion."
    return {"reply":answer}
