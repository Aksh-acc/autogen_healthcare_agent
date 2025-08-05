from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import DiGraphBuilder, GraphFlow
from autogen_ext.models.ollama import OllamaChatCompletionClient
from autogen_agentchat.ui import Console
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.conditions import TextMentionTermination
import os
from data.hospitals_data import hospital_data
client  = OllamaChatCompletionClient(model = "llama3")


#hospital locator tool

async def hospital_locator(query: dict) -> str:
    """
    Core logic to find hospitals based on location. 
    """
    location = query.get("location", "")

    if not hospital_data:
        return "No hospital data available."
    matched = [
        hospital for hospital in hospital_data
        if location.lower() in hospital.get("city", "").lower()
    ]

    if not matched:
        return f"No hospitals found in or near {location}."

    response = f"Nearby Hospitals in {location.title()}:\n"
    for hospital in matched[:5]:  # Limit to top 5
        response += (
            f"- {hospital.get('name', 'N/A')}\n"
            f"  Address: {hospital.get('address', 'N/A')}\n"
            f"  Phone: {hospital.get('phone', 'N/A')}\n\n"
        )

    return response.strip()

planning_agent = AssistantAgent(
    "PlanningAgent",
    description="An agent for planning tasks, this agent should be the first to engage when given a new task.",
    model_client=client,
    system_message="""
    You are a planning agent.
    Your job is to break down complex tasks into smaller, manageable subtasks.
    Your team members are:
        symptom_classifier_agent: An agent that classifies symptoms based on user input.
        medical_knowledge_agent: An agent that checks if the user query is related to a medical
        condition provided by the user.
        advice_generator_agent: An agent that generates actionable medical advice and home remedies.
        hospital_locator_agent: An agent that finds nearby hospitals based on the user's location.
        

    You only plan and delegate tasks - you do not execute them yourself.

    When assigning tasks, use this format:
    1. <agent> : <task>

    After all tasks are complete, summarize the findings and end with "TERMINATE".
    """,
)
 # first agent  - symptom classifier agent

symptom_classifier_agent = AssistantAgent(
    "symptom_classifier_agent",
    model_client  = client,
    system_message = "analyze the user input to accurately categorize symptoms based on your extensive knowledge."

)
# second agent - medical knowledge agent
medical_knowledge_agent = AssistantAgent(
    "medical_knowledge_agent",
    model_client  = client,
    system_message = "UNderstand the user query and check if it is related to medical_condition provided by the user."
)
# third agent - advice generator agent
advice_generator_agent = AssistantAgent(
    "advice_generator_agent",
    model_client  = client,
    system_message = "Generate a full in depth summary of suggested actionable medical advice and if needed relevant home remedies based on symptoms and medical history."
)
# fourth agent - hospital locator agent
hospital_locator_agent = AssistantAgent(
    "hospital_locator_agent",
    model_client  = client,
    tools = [],
    system_message = "assess the user location then find closest hospitals relevant to their current location.Dont ask for any extra information, just use the location provided by the user."
)

selector_prompt = """Select an agent to perform task.

{roles}

Current conversation context:
{history}

Read the above conversation, then select an agent from {participants} to perform the next task.
Make sure the planner agent has assigned tasks before other agents start working.
Only select one agent.
"""
text_mention_termination = TextMentionTermination("TERMINATE")
# max_messages_termination = MaxMessageTermination(max_messages=25)
termination = text_mention_termination 
team = SelectorGroupChat(
    participants = [planning_agent ,symptom_classifier_agent, medical_knowledge_agent, advice_generator_agent, hospital_locator_agent],
    selector_prompt = selector_prompt,
    model_client = client,
    termination_condition = termination

)
# builder = DiGraphBuilder()
# builder.add_node(planning_agent).add_node(symptom_classifier_agent).add_node(medical_knowledge_agent).add_node(advice_generator_agent)
# builder.add_edge(planning_agent, symptom_classifier_agent)
# builder.add_edge(symptom_classifier_agent, medical_knowledge_agent)
# builder.add_edge(medical_knowledge_agent, advice_generator_agent)
# graph = builder.build()
# flow = GraphFlow(participants = builder.get_participants(), graph = graph)

import asyncio

async def main():
    await Console(team.run_stream(task = "i live in jaipur can you tell me about the nearby hospitals?"))

if __name__ == "__main__":
    asyncio.run(main())