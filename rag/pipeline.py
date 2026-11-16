from rag.query_processor import process_query
from rag.corrective_retriever import CorrectiveRetriever
from rag.vector_retriever import VectorRetriever
from rag.general_graph_retriever import GeneralGraphRetriever
from rag.context_builder import build_context
from rag.grader import grade_retrieval, is_semantically_relevant


class CRAGPipeline:

    def __init__(self):
        self.retriever = CorrectiveRetriever()
        self.vector_retriever = VectorRetriever()
        self.general_graph_retriever = GeneralGraphRetriever()

    def run(self, query):
        processed = process_query(query)
        cve = processed.get("cve")

        graph_result = None
        if cve:
            graph_result = self.retriever.retrieve(cve)

        general_graph_result = (
            self.general_graph_retriever.retrieve(query, top_k=5)
            if not cve
            else {
                "connections": [],
                "entity_count": 0,
                "status": "exact_cve_graph_retrieval_used",
            }
        )

        # Keep the complete vector ranking for reproducible evaluation.
        # Context construction still uses the relevance-filtered subset below.
        ranked_semantic_evidence = self.vector_retriever.retrieve(
            query,
            top_k=8
        )

        merged = {
            "cve": cve,
            "query": query,
            "description": "",
            "cve_in_graph": bool(
                graph_result
                and graph_result.get("context")
                and graph_result["context"].get("cve", "").upper()
                == (cve or "").upper()
            ),
            "products": [],
            "evidence": [],
            "connections": [],
            "graph_entities": general_graph_result.get("connections", []),
            "semantic_evidence": ranked_semantic_evidence
        }

        if graph_result and graph_result.get("context"):
            graph_context = graph_result["context"]
            merged["description"] = graph_context.get("description") or ""
            merged["products"] = graph_context.get("products") or []
            merged["evidence"] = graph_context.get("evidence") or []
            merged["connections"] = graph_context.get("connections") or []

        grading = grade_retrieval(merged)

        relevant_semantic_evidence = [
            item for item in ranked_semantic_evidence
            if is_semantically_relevant(item, query, cve)
        ]

        merged["semantic_evidence"] = relevant_semantic_evidence

        context = build_context(merged)

        return {
            "status": "success",
            "query": query,
            "cve": cve,
            "context": context,
            "grading": grading,
            "correction_used": bool(
                graph_result and graph_result.get("correction_used")
            ),
            "retrieval_mode": "hybrid_vector_and_graph",
            "relevant_semantic_evidence_count": len(
                relevant_semantic_evidence
            ),
            "semantic_evidence_count": len(ranked_semantic_evidence),
            "ranked_semantic_evidence": ranked_semantic_evidence,
            "relevant_semantic_evidence": relevant_semantic_evidence,
            "graph_retrieval": graph_result,
            "general_graph_retrieval": general_graph_result
        }

    def close(self):
        self.retriever.close()
        self.vector_retriever.close()
        self.general_graph_retriever.close()
