from google.adk.agents import SequentialAgent

# Import subagents
from kong_agent.subagents.email_extraction_agent.agent import EmailExtractionAgent
from kong_agent.subagents.service_pathfinder_agent.agent import ServicePathfinderAgent
from kong_agent.subagents.change_recommender_agent.agent import KongChangeRecommenderAgent
from kong_agent.subagents.file_modifier_agent.agent import KongFileModifierAgent

root_agent = SequentialAgent(
    name="KongConfigModificationPipeline",
    description="""
    Manager Agent for handling client configuration change requests.

    This pipeline:
    1. Extracts endpoints from user email
    2. Identifies candidate Kong YAML config files where changes should be applied
    3. Recommends specific changes (add/modify/remove)
    4. Applies changes to the YAML files and validates them
    """,
    sub_agents=[
        EmailExtractionAgent,
        ServicePathfinderAgent,
        KongChangeRecommenderAgent,
        KongFileModifierAgent,
    ],
)