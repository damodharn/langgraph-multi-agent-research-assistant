import logging

from config import MAX_RETRIES
from state import ResearchState, SearchResult
from utils import remove_duplicates


def planner_node(state: ResearchState, *, chain) -> ResearchState:
    return chain.invoke({"topic": state["topic"]}).model_dump()


def search_questions(questions: list[str], client) -> list[SearchResult]:
    findings = []
    for question in questions:
        try:
            response = client.search(query=question, search_depth="basic",
                                     max_results=2, include_answer=False)
        except Exception as exc:
            logging.warning("Search failed (%s) for %s", type(exc).__name__, question)
            continue
        for page in response["results"]:
            findings.append(SearchResult(
                question=question, title=page["title"], url=page["url"],
                content=page["content"], score=page["score"],
            ))
    return remove_duplicates(findings)


def web_research_node(state: ResearchState, *, client) -> ResearchState:
    findings = search_questions(state["research_questions"], client)
    if not findings:
        raise RuntimeError("No initial results. Check Tavily access or change the topic.")
    return {"research_findings": findings}


def critic_node(state: ResearchState, *, chain) -> ResearchState:
    findings = [
        {"question": item["question"], "content": item["content"]}
        for item in state["research_findings"]
    ]
    evaluation = chain.invoke({
        "topic": state["topic"],
        "research_questions": state["research_questions"],
        "research_findings": findings,
    })
    return evaluation.model_dump()


def route_after_critic(state: ResearchState) -> str:
    if (state["is_sufficient"] or not state["follow_up_queries"]
            or state.get("retry_count", 0) >= MAX_RETRIES):
        return "writer"
    return "additional_research"


def additional_research_node(state: ResearchState, *, client) -> ResearchState:
    new = search_questions(state["follow_up_queries"], client)
    combined = state["research_findings"] + new
    return {
        "research_findings": remove_duplicates(combined),
        "retry_count": state.get("retry_count", 0) + 1,
    }


def writer_node(state: ResearchState, *, chain) -> ResearchState:
    fields = ("question", "title", "url", "content")
    findings = [
        {key: record[key] for key in fields}
        for record in state["research_findings"]
    ]
    response = chain.invoke({
        "topic": state["topic"],
        "research_questions": state["research_questions"],
        "research_findings": findings,
        "missing_information": state["missing_information"],
    })
    report = response.content
    if not isinstance(report, str) or not report.strip():
        raise RuntimeError("Writer returned no Markdown text.")
    return {"final_report": report}
