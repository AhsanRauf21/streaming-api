
import json

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from langgraph.graph import StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages

from langchain_core.messages import HumanMessage
from langchain_openrouter import ChatOpenRouter

from typing import Annotated
from typing_extensions import TypedDict

from dotenv import load_dotenv


load_dotenv()

app = FastAPI()



app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



model = ChatOpenRouter(
    model="nvidia/nemotron-3.5-super-vl:free",
    streaming=True
)




class MesState(TypedDict):
    messages: Annotated[list, add_messages]


def node_a(state: MesState):

    messages = state["messages"]

    result = model.invoke(messages)

    return {
        "messages": [result]
    }




memory = InMemorySaver()


graph = (
    StateGraph(MesState)
    .add_node("message", node_a)
    .set_entry_point("message")
    .compile(checkpointer=memory)
)




class ChatRequest(BaseModel):
    message: str
    thread_id: str


@app.post("/chat")
async def chat(data: ChatRequest):

    user_message = data.message
    thread_id = data.thread_id

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    def generate():

        try:

            for message_chunk, metadata in graph.stream(
                {
                    "messages": [
                        HumanMessage(content=user_message)
                    ]
                },
                stream_mode="messages",
                config=config
            ):

                content = message_chunk.content

                if isinstance(content, str) and content:

                    yield (
                        "data: "
                        + json.dumps({
                            "token": content
                        })
                        + "\n\n"
                    )

            yield (
                "data: "
                + json.dumps({
                    "done": True
                })
                + "\n\n"
            )

        except Exception as e:

            yield (
                "data: "
                + json.dumps({
                    "error": str(e)
                })
                + "\n\n"
            )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )




@app.get("/")
async def home():

    return {
        "status": "Chatbot API running"
    }
