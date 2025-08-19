import asyncio
import logging
import httpx

from typing import Any, Dict, List
from uuid import uuid4
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from pydantic import BaseModel
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import     MessageSendParams, SendMessageRequest

class AgentState(BaseModel):
  messages: List[BaseMessage]
  a2a_response: str = ""
  error: str = ""


class A2AAgent:
    """LangGraph Agent that communicates with A2A app."""
    def __init__(self, a2a_base_url: str = "http://localhost:10000"):
      self.a2a_base_url = a2a_base_url
      self.logger = logging.getLogger("A2A Client")

    async def _call_a2a_agent(self, state: AgentState) -> Dict[str, Any]:
      try:
        last_message = None
        for msg in reversed(state.messages):
          if isinstance(msg, HumanMessage):
            last_message = msg.content
            break
        if not last_message:
          return {
            "error": "No human message found",
            "messages": state.messages + [AIMessage(content="No message to process")]
          }
        self.logger.info(f"Sending message to A2A agent: {last_message}")
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as httpx_client:
          resolver = A2ACardResolver(
            httpx_client=httpx_client, 
            base_url=self.a2a_base_url,
          )
          agent_card = await resolver.get_agent_card()
          self.logger.info("Successfully fetched agent card")
          client = A2AClient(httpx_client=httpx_client,agent_card=agent_card)
          send_message_payload = {
            'message': {
              'role': 'user',
              'parts': [{'kind': 'text', 'text': last_message}],
              'message_id': uuid4().hex,
            },
          }
          message_request = SendMessageRequest(
            id=str(uuid4()),
            params=MessageSendParams(**send_message_payload),
          )
          self.logger.info("Sending message to A2A agent...")
          response = await client.send_message(message_request)
          self.logger.info(f"Received response: {response}")
          try:
            result = response.root.result
            artifact = result.artifacts[0]
            part = artifact.parts[0]
            response_content = part.root.text
            self.logger.info(f"Successfully extracted text from artifacts")
          except Exception as e:
              self.logger.warning(f"Could not access response object structure: {e}")
              response_content = "Could not extract response text"
          self.logger.info(f"🪄 Final response content: {response_content[:100]}...")
          new_messages = state.messages + [AIMessage(content=f"A2A Agent Response: {response_content}")]
          return {
              "messages": new_messages,
              "a2a_response": response_content,
              "error": ""
          }

      except Exception as e:
        error_msg = f"Error calling A2A agent: {str(e)}"
        self.logger.error(error_msg)
        return {
          "error": error_msg,
          "messages": state.messages + [AIMessage(content=f"Error: {error_msg}")]
        }

    def _should_continue(self, state: AgentState) -> str:
      if state.error:
        return END
      if state.a2a_response:
        return END
      return "call_a2a"

    def build_graph(self):
      graph = StateGraph(AgentState)
      graph.add_node("call_a2a", self._call_a2a_agent)
      graph.set_entry_point("call_a2a")
      graph.add_conditional_edges(
        "call_a2a",
        self._should_continue,
        {
          "call_a2a": "call_a2a",
          END: END
        }
      )
      return graph.compile()


async def run_agent(message: str, a2a_base_url: str = "http://localhost:10000"):
  logging.basicConfig(level=logging.INFO)
  logger = logging.getLogger(__name__)
  agent = A2AAgent(a2a_base_url)
  graph = agent.build_graph()
  initial_state = AgentState(messages=[HumanMessage(content=message)])
  logger.info(f"Agent with message: {message}")
  result = await graph.ainvoke(initial_state)
  logger.info("Agent completed")
  return result

async def main():
  message = "What are the different NASCAR competitions?"
  try:
    result = await run_agent(message)
    print(f"❓ -> {message}")
    print(f"✅ Response:\n")
    print(f"{result.get('a2a_response', 'No response')}")
  except Exception as e:
    print(f"Failed: {str(e)}")


if __name__ == "__main__":
  asyncio.run(main())