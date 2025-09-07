import os
import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from typing_extensions import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import PyPDF2
from io import BytesIO

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

model = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-lite",
    temperature=0.3,
    max_tokens=500,
)

class State(TypedDict):
    messages: Annotated[list, add_messages]

def responses(state: State) -> State:
    return {"messages": model.invoke(state["messages"])}

graph_builder = StateGraph(State)
graph_builder.add_node("responses", responses)
graph_builder.add_edge(START, "responses")
graph_builder.add_edge("responses", END)

memory = MemorySaver()
graph_base = graph_builder.compile(checkpointer=memory)

config = {
    "configurable": {"thread_id": "1"},
    "system_prompt": "You are a clear, concise tutor. Explain your reasoning step-by-step.",
    "temperature": 0.3,
}

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

class WebChatRequest(BaseModel):
    url: str
    question: str

@app.post("/chat")
def chat(req: ChatRequest):
    response = graph_base.invoke(State(messages=[{"role": "user", "content": req.message}]), config)
    return {"reply": response["messages"][-1].content}

@app.post("/chat_web")
def chat_web(req: WebChatRequest):
    # Fetch and parse webpage
    try:
        page = requests.get(req.url, timeout=10)
        soup = BeautifulSoup(page.content, "html.parser")
        text = soup.get_text(separator="\n", strip=True)
        text = text[:3000]  # avoid token overflow
    except Exception as e:
        return {"error": f"Failed to fetch content: {str(e)}"}

    prompt = f"Here is some webpage content:\n\n{text}\n\nUser's Question: {req.question}"
    response = graph_base.invoke(State(messages=[{"role": "user", "content": prompt}]), config)
    return {"reply": response["messages"][-1].content}

@app.post("/chat_pdf")
async def chat_pdf(file: UploadFile = File(...), question: str = Form(...)):
    try:
        pdf_bytes = await file.read()
        pdf_stream = BytesIO(pdf_bytes)
        reader = PyPDF2.PdfReader(pdf_stream)

        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"

        text = text[:3000]  # limit length for safety
    except Exception as e:
        return {"error": f"Failed to read PDF: {str(e)}"}

    prompt = f"Here is some PDF content:\n\n{text}\n\nUser's Question: {question}"
    response = graph_base.invoke(State(messages=[{"role": "user", "content": prompt}]), config)
    return {"reply": response["messages"][-1].content}

def run_api():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
