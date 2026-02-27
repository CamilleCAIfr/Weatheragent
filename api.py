from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests, os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city name."""
    geo = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1").json()
    if not geo.get("results"):
        return f"City '{city}' not found."
    lat, lon = geo["results"][0]["latitude"], geo["results"][0]["longitude"]
    cw = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true").json()["current_weather"]
    return f"🌡️ {cw['temperature']}°C | 💨 {cw['windspeed']} km/h"

llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.environ.get("OPENAI_API_KEY"))
agent = create_react_agent(model=llm, tools=[get_weather], prompt="You are a helpful weather assistant.")

class Query(BaseModel):
    message: str

@app.post("/chat")
async def chat(query: Query):
    result = agent.invoke({"messages": [{"role": "user", "content": query.message}]})
    return {"response": result["messages"][-1].content}