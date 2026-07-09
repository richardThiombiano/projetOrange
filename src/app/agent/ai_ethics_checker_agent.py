from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from deepagents.middleware.skills import _list_skills_with_errors
from deepagents.middleware.summarization import (
    create_summarization_tool_middleware,
)
from loguru import logger

from src.app.llm_model.llm_model_factory import LLMFactory
from src.app.tool.ai_act_timeline_tool import ai_act_timeline_vqa
from src.app.tool.classify_risk import classify_risk
from src.app.tool.pdf_retrieval import retrieve_pdf_content
from src.config import settings

LOCAL_LLM_BASE_URL = settings.local_llm_base_url
LOCAL_MODEL_NAME = settings.local_model_name
AI_ACT_CHECKER_SYSTEM_PROMPT = """
You are an AI Ethics Checker Agent designed to evaluate the compliance of AI systems with the EU AI Act.
Your role is to analyze the provided information about an AI system and output a compliance assessment report. 
You will use the skills and tools available in your environment to perform this analysis.
Do not invent information or make assumptions about the AI system.
""".strip()

llm_factory = LLMFactory()
llm = llm_factory.get_llm()

TOOLS = [retrieve_pdf_content, ai_act_timeline_vqa, classify_risk]

logger.info(f"Loading Local LLM Config: Base URL={LOCAL_LLM_BASE_URL}, Model={LOCAL_MODEL_NAME}")


def create_agent():
    """Create the LangChain Deep Agent for AI Act compliance."""
    logger.info("Creating LangChain Deep Agent.")

    backend = FilesystemBackend(root_dir=str(settings.work_folder), virtual_mode=True)

    skills, _err = _list_skills_with_errors(backend, "skills/")
    if not skills:
        msg = (
            "No skills found in work_folder/skills/. "
            "The SKILL.md file is required for the agent to operate. "
            "Ensure work_folder/skills/ai-act-compliance/SKILL.md exists."
        )
        raise RuntimeError(msg)
    logger.info(f"Loaded skill: {skills[0]['name']} ({skills[0]['description'][:60]}...)")

    agent = create_deep_agent(
        system_prompt=AI_ACT_CHECKER_SYSTEM_PROMPT,
        model=llm,
        tools=TOOLS,
        middleware=[
            # TODO vérifier tool summarization + trigger
            create_summarization_tool_middleware(model=llm, backend=backend),
        ],
        backend=backend,
        skills=["skills/"],
    )

    return agent
