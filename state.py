from typing import TypedDict


class SearchResult(TypedDict):
    question: str
    title: str
    url: str
    content: str
    score: float


class ResearchState(TypedDict, total=False):
    topic: str
    research_questions: list[str]
    research_findings: list[SearchResult]
    is_sufficient: bool
    missing_information: list[str]
    follow_up_queries: list[str]
    retry_count: int
    final_report: str
