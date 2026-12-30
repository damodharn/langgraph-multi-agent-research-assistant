import unittest
from unittest.mock import Mock

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from graph import build_graph
from nodes import route_after_critic
from schemas import ResearchEvaluation, ResearchPlan
from utils import remove_duplicates


class WorkflowTests(unittest.TestCase):
    def run_graph(self, decisions, empty=False):
        decisions = iter(decisions)
        llm = RunnableLambda(lambda prompt: AIMessage(content="# Report"))

        def evaluate(prompt):
            sufficient = next(decisions)
            return ResearchEvaluation(
                is_sufficient=sufficient,
                missing_information=[] if sufficient else ["Evidence"],
                follow_up_queries=[] if sufficient else ["Follow up"],
            )

        llm.with_structured_output = Mock(side_effect=[
            RunnableLambda(lambda prompt: ResearchPlan(research_questions=["A", "B"])),
            RunnableLambda(evaluate),
        ])
        search = Mock()
        page = dict(title="Example", url="https://example.org", score=0.7, content="Test")
        search.search.return_value = {"results": [] if empty else [page]}
        app = build_graph(llm, search)
        state = app.invoke({"topic": "Test", "retry_count": 0})
        self.assertEqual(state["final_report"], "# Report")
        return state

    def test_direct_writer(self):
        self.assertEqual(self.run_graph([True])["retry_count"], 0)

    def test_one_follow_up(self):
        state = self.run_graph([False, True])
        self.assertEqual(state["retry_count"], 1)
        self.assertEqual(len(state["research_findings"]), 3)

    def test_retry_limit(self):
        state = self.run_graph([False, False, False])
        self.assertEqual(state["retry_count"], 2)
        self.assertFalse(state["is_sufficient"])
        self.assertEqual(len(state["research_findings"]), 3)

    def test_no_queries(self):
        self.assertEqual(route_after_critic(
            {"is_sufficient": False, "follow_up_queries": []}), "writer")

    def test_empty_search(self):
        with self.assertRaisesRegex(RuntimeError, "No initial results"):
            self.run_graph([], empty=True)

    def test_same_page_different_questions(self):
        a = dict(question="A", title="Page", url="url", content="text", score=0.5)
        b = dict(a, question="B")
        self.assertEqual(remove_duplicates([a, dict(a, score=0.8), b]), [a, b])
