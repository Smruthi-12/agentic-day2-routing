from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
import operator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

#from langchain_openai import ChatOpenAI

### 1.  Project Setup

load_dotenv()

#llm_openai = ChatOpenAI(model="gpt-4.1-nano") #gpt-4.1-mini
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

### 2. Define Support State

class SupportState(TypedDict):
	messages: Annotated[list[BaseMessage], operator.add]
	should_escalate: bool
	issue_type: str
	user_tier: str  # "vip" or "standard"
	

## 3. Build the Routing Function

def route_by_tier(state: SupportState) -> str:
	"""Route based on user tier."""
	if state.get("user_tier") == "vip":
		return "vip_path"
	return "standard_path"

## 4. Create Nodes

def check_user_tier_node(state: SupportState):
	"""Decide if user is VIP or standard (mock implementation)."""
	print(state["messages"][0])
	first_message = state["messages"][0].content.lower()
	if "vip" in first_message or "premium" in first_message:
		return {"user_tier": "vip"}
	return {"user_tier": "standard"}


def vip_agent_node(state: SupportState):
	"""VIP path: fast lane, no escalation."""
	# You can call an LLM here if you want.
	# For the assignment it is fine to just set a friendly VIP response.
	return {
		"should_escalate": False,
	}


def standard_agent_node(state: SupportState):
	"""Standard path: may escalate."""
	# For now, just mark should_escalate = True to simulate escalation.
	return {
		"should_escalate": True,
	}


## 5.  Wire Up the Graph

def build_graph():
	workflow = StateGraph(SupportState)
	workflow.add_node("check_tier", check_user_tier_node)
	workflow.add_node("vip_agent", vip_agent_node)
	workflow.add_node("standard_agent", standard_agent_node)
	workflow.set_entry_point("check_tier")
	workflow.add_conditional_edges(
		"check_tier",
		route_by_tier,
		{
			"vip_path": "vip_agent",
			"standard_path": "standard_agent",
		},
	)
	workflow.add_edge("vip_agent", END)
	workflow.add_edge("standard_agent", END)
	return workflow.compile()

## 6. Run the Graph for Both Paths


def main() -> None:
	graph = build_graph()

	vip_result = graph.invoke({
		"messages": [HumanMessage(content="I'm a VIP customer, please check my order")],
		"should_escalate": False,
		"issue_type": "",
		"user_tier": "",
	})
	print("VIP result:", vip_result.get("user_tier"), vip_result.get("should_escalate"))
	

	standard_result = graph.invoke({
		"messages": [HumanMessage(content="Check my order status")],
		"should_escalate": False,
		"issue_type": "",
		"user_tier": "",
	})
	print("Standard result:", standard_result.get("user_tier"), standard_result.get("should_escalate"))



if __name__ == "__main__":
	main()