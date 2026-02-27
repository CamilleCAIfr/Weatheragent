import requests
import os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# ── 1. Weather Tool ──────────────────────────────────────────────
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city name."""
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
    geo = requests.get(url).json()

    if not geo.get("results"):
        return f"City '{city}' not found."

    lat = geo["results"][0]["latitude"]
    lon = geo["results"][0]["longitude"]

    weather_url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}&current_weather=true"
    )
    data = requests.get(weather_url).json()
    cw = data["current_weather"]

    return (
        f"Weather in {city}:\n"
        f"  🌡️  Temperature : {cw['temperature']}°C\n"
        f"  💨  Wind Speed  : {cw['windspeed']} km/h\n"
        f"  🕐  Time        : {cw['time']}"
    )

# ── 2. LLM + Agent (LangGraph style) ────────────────────────────
llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    api_key=os.environ.get("OPENAI_API_KEY")
)

agent = create_react_agent(
    model=llm,
    tools=[get_weather],
    prompt="You are a helpful weather assistant. Always use the get_weather tool to answer weather questions."
)

# ── 3. Chat Loop ─────────────────────────────────────────────────
print("🌤️  Weather AI Agent — type 'quit' to exit\n")
while True:
    user_input = input("You: ")
    if user_input.lower() in ("quit", "exit"):
        break

    result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    print(f"\nAgent: {result['messages'][-1].content}\n")