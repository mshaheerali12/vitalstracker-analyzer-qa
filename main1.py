from langgraph.graph import StateGraph,START,END
from typing import TypedDict,List,Annotated,Optional
from dotenv import load_dotenv
import os
import json
from openai import OpenAI
from fastapi import FastAPI,Request,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

load_dotenv()
API_KEY=os.getenv("OPENAI_API_KEY")
client=OpenAI(api_key=API_KEY)
app=FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
GLOBAL_STATE: dict = {}
class maternal(TypedDict):
    vitals:dict
    trimester:str
    analysis: Optional[str]
    status: Optional[str]  
    risk_level: Optional[str]           
    risks: Optional[List[str]]
    precautions: Optional[List[str]]
    question: Optional[str]
    answer: Optional[str]



def analyze_vitals(state: maternal) -> maternal:
    prompt = f"""
You are a maternal health education assistant.
Educational only.

Trimester: {state['trimester']}
Vitals: {state['vitals']}

Return STRICT JSON:
{{
  "status": "Stable | Needs Monitoring | Unstable",
  "risk_level": "Low | Moderate | High",
  "risks": ["..."],
  "precautions": ["..."]
}}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    try:
     data = json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
     raise HTTPException(status_code=500, detail="Model returned invalid JSON")

    state.update(data)
    state["analysis"] = response.choices[0].message.content

    return state
def qa_analysis(state: maternal) -> maternal:
    prompt = f"""
You are a maternal health assistant.

Context:
Risk Level: {state['risk_level']}
Risks: {state['risks']}
Precautions: {state['precautions']}

User Question:
{state['question']}

Rules:
- Educational only
- Use the context above
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    state["answer"] = response.choices[0].message.content
    return state
def route(state: maternal):
    if state.get("question"):
        return "qa"
    return "risk_analysis"

graph = StateGraph(maternal)

graph.add_node("risk_analysis", analyze_vitals)
graph.add_node("qa", qa_analysis)

graph.add_conditional_edges(
    START,
    route,
    {
        "risk_analysis": "risk_analysis",
        "qa": "qa"
    }
)

graph.add_edge("risk_analysis", END)
graph.add_edge("qa", END)

app_graph = graph.compile()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.post("/vitals")
async def vitals_input(data: dict):
    if "vitals" not in data or "trimester" not in data:
        raise HTTPException(status_code=400, detail="Invalid payload")

    GLOBAL_STATE.clear()
    GLOBAL_STATE.update({
        "vitals": data["vitals"],
        "trimester": data["trimester"]
    })
    return {"message": "Vitals saved"}
@app.post("/analyze")
async def analyze():
    final_state = app_graph.invoke(GLOBAL_STATE)
    GLOBAL_STATE.update(final_state)
    return {
        "status": final_state["status"],
        "risk_level": final_state["risk_level"],
        "risks": final_state["risks"],
        "precautions": final_state["precautions"]
    }
@app.post("/qa")
async def qa_api(question: dict):
    GLOBAL_STATE["question"] = question["question"]
    final_state = app_graph.invoke(GLOBAL_STATE)
    GLOBAL_STATE.update(final_state)
    return {"answer": final_state["answer"]}
@app.get("/")
def vitals_page(request: Request):
    return templates.TemplateResponse("vitals.html", {"request": request})


@app.get("/symptoms")
def symptoms_page(request: Request):
    return templates.TemplateResponse("symptoms.html", {"request": request})


@app.get("/qa.html")
def qa_page(request: Request):
    return templates.TemplateResponse("qa.html", {"request": request})