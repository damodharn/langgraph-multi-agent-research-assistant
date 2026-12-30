from functools import partial

from langgraph.graph import END, START, StateGraph

from nodes import (additional_research_node, critic_node, planner_node,
                   route_after_critic, web_research_node, writer_node)
from prompts import critic_prompt, planner_prompt, writer_prompt
from schemas import ResearchEvaluation, ResearchPlan
from state import ResearchState


def build_graph(llm, tavily):
    planner = planner_prompt | llm.with_structured_output(ResearchPlan, method="json_schema")
    critic = critic_prompt | llm.with_structured_output(ResearchEvaluation, method="json_schema")
    writer = writer_prompt | llm

    # Bind each service once so LangGraph only needs to pass the state.
    graph = StateGraph(ResearchState)
    graph.add_node("planner", partial(planner_node, chain=planner))
    graph.add_node("research", partial(web_research_node, client=tavily))
    graph.add_node("critic", partial(critic_node, chain=critic))
    graph.add_node("additional", partial(additional_research_node, client=tavily))
    graph.add_node("writer", partial(writer_node, chain=writer))

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "research")
    graph.add_edge("research", "critic")
    graph.add_conditional_edges("critic", route_after_critic, {
        "writer": "writer", "additional_research": "additional"
    })
    graph.add_edge("additional", "critic")
    graph.add_edge("writer", END)
    return graph.compile()
