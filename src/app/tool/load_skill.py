from pathlib import Path
from typing import Callable, TypedDict

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain.messages import SystemMessage
from langchain.tools import tool
from loguru import logger

SKILLS_DIR = Path(__file__).parent.parent / "skills"


def _read_skill_file(skill_name: str, filename: str = "SKILL.md") -> str:
    """Read a skill markdown file from the skills directory."""
    skill_path = SKILLS_DIR / skill_name / filename
    if not skill_path.exists():
        logger.error(f"Skill file not found: {skill_path}")
        return f"Skill file not found: {skill_path}"
    return skill_path.read_text(encoding="utf-8")


@tool
def load_skill(skill_name: str) -> str:
    """Load a specialized skill prompt with its full context.

    Available skills:
    - text2sql: T-SQL query generation for the BIRD advertising BI platform (Orange Advertising)

    Returns the skill's prompt, schema, business rules, and SQL templates.
    """
    skill_content = _read_skill_file(skill_name)
    if skill_content.startswith("Skill file not found"):
        return skill_content

    # Also load reference files if they exist
    refs_dir = SKILLS_DIR / skill_name / "references"
    if refs_dir.exists():
        for ref_file in sorted(refs_dir.glob("*.md")):
            skill_content += f"\n\n---\n\n# Reference: {ref_file.stem}\n\n"
            skill_content += ref_file.read_text(encoding="utf-8")

    return skill_content


class Skill(TypedDict):
    name: str
    description: str


# Define available skills — content is loaded on demand from skills/<name>/SKILL.md
SKILLS: list[Skill] = [
    {
        "name": "text2sql",
        "description": (
            "Generate T-SQL SELECT queries for the BIRD advertising BI platform (Orange Advertising). "
            "Covers campaign performance, revenue, impressions, clicks, conversions "
            "across PBRDDWH and PBRDRPT databases. "
            "Use when the user asks business questions about advertising KPIs, campaigns, "
            "advertisers, agencies, offers, or sites."
        ),
    },
]


class SkillMiddleware(AgentMiddleware):
    """Middleware that injects skill descriptions into the system prompt
    and exposes the load_skill tool so the agent can fetch full skill content on demand."""

    # Register the load_skill tool as a class variable
    tools = [load_skill]

    def __init__(self):
        """Initialize and generate the skills prompt from SKILLS."""
        skills_list = []
        for skill in SKILLS:
            skills_list.append(f"- **{skill['name']}**: {skill['description']}")
        self.skills_prompt = "\n".join(skills_list)

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Sync: Inject skill descriptions into system prompt."""
        skills_addendum = (
            f"\n\n## Available Skills\n\n{self.skills_prompt}\n\n"
            "Use the **load_skill** tool to retrieve the full schema, business rules, "
            "and SQL templates before generating any query. "
            "Always call `load_skill('text2sql')` when handling data or SQL questions."
        )

        # Append to system message content blocks if they exist
        if request.system_message is None:
            new_system_message = SystemMessage(content=skills_addendum)
        elif hasattr(request.system_message, "content_blocks") and request.system_message.content_blocks:
            new_content = list(request.system_message.content_blocks) + [{"type": "text", "text": skills_addendum}]
            new_system_message = SystemMessage(content=new_content)
        elif hasattr(request.system_message, "content") and request.system_message.content:
            new_content = f"{request.system_message.content}\n\n{skills_addendum}"
            new_system_message = SystemMessage(content=new_content)
        else:
            new_system_message = SystemMessage(content=skills_addendum)

        modified_request = request.override(system_message=new_system_message)
        return handler(modified_request)
