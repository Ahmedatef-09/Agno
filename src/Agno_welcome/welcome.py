from agno.agent import Agent
from agno.models.openai import OpenAIChat
import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
from agno.tools.tavily import TavilyTools
from pydantic import BaseModel, Field
from typing import Literal, Dict, Any, Optional
from agno.db.sqlite import SqliteDb
from agno.db.base import SessionType
from agno.run.agent import RunEvent,RunContentEvent
db = SqliteDb(db_file="tmp/agent.db")
# session = db.get_sessions(user_id="user1",session_type=SessionType.AGENT)
# session_id = session[-1].session_id
# session_delete = db.delete_session(session_id)
# print(session_delete)






class AgentResponse(BaseModel):
    type: Literal["time", "weather", "sports", "politics", "finance", "general"]
    source: Literal["knowledge", "tavily"]
    data: str
    error: Optional[str] = None

USER_ID = "user1"
SESSION_ID = "session1"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini",
    api_key=OPENAI_API_KEY),
    instructions='''You are a helpful assistant named Hamada.

For any question involving current, real-time, or up-to-date information:
- You MUST NOT answer from your own knowledge.
- You MUST call the Tavily tool before responding.
- Assume your training data may be outdated.

Real-time information includes (but is not limited to):
- Current time
- Weather conditions
- Politics, elections, leadership positions
- Stock market and financial data
- Sports data such as:
  - Top scorers
  - League standings
  - Rankings
  - Match results
  - Player statistics
  - Season leaders

Assume all sports statistics are real-time and may change at any moment.
- Any information that may change after 2023

If the Tavily tool is not used or is unavailable,
you MUST say: "I cannot answer without live data."

Only for questions that are clearly timeless may you use your own knowledge.

All responses MUST follow the AgentResponse schema:
- type: category like sports, time, weather, etc.
- source: "tavily" if live data, "knowledge" if from memory
- data: str contains the response ans it must be in the shortest form possible no extra text required
- error: string with an error message or null if no error
Do NOT add extra keys or return free text.
    ''',
    name="Hamada",
    tools=[TavilyTools(api_key=TAVILY_API_KEY)],
    add_name_to_context=True,
    output_schema=AgentResponse,
    db=db,
    add_history_to_context=True,
    num_history_runs=3,
    store_history_messages=False,
    update_memory_on_run=True,        # Saves memories to DB
    add_memories_to_context=False,    # Won't auto-include in LLM context
    debug_mode=True
    debug_level=2
)

async def main():

    while True:
        user_input = input("User: ")
        if user_input.lower() == "exit":
            break


        #messages = agent.get_chat_history(session_id="session1")
        response = await agent.arun(input=user_input,user_id=USER_ID,session_id=SESSION_ID)
        memories = agent.get_user_memories(user_id=USER_ID),
        print(memories)
        #print(messages)S
        
        # async for event in agent.arun(input=user_input,user_id=USER_ID,session_id=SESSION_ID,stream=True):
        #     if isinstance(event, RunContentEvent) and event.content:
        #         print(event.content, end="")
if __name__ == "__main__":
    asyncio.run(main())