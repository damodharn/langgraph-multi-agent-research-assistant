from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    research_questions: list[str] = Field(min_length=2, max_length=2)


class ResearchEvaluation(BaseModel):
    is_sufficient: bool
    missing_information: list[str]
    follow_up_queries: list[str] = Field(max_length=2)
