from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from agent.agentic_workflow import GraphBuilder
from starlette.responses import JSONResponse
import logging
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
load_dotenv()

logger = logging.getLogger(__name__)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # set specific origins in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class QueryRequest(BaseModel):
    question: str

@app.post("/query")
async def query_travel_agent(query:QueryRequest):
    try:
        graph = GraphBuilder(model_provider="groq")
        react_app = graph()
        messages = {"messages": [HumanMessage(content=query.question)]}
        output = react_app.invoke(messages)

        if isinstance(output, dict) and "messages" in output:
            final_output = output["messages"][-1].content
        else:
            final_output = str(output)
        
        return {"answer": final_output}
    except Exception as e:
        logger.exception("Travel agent query failed")
        return JSONResponse(status_code=500, content={"error": str(e)})