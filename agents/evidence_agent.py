from claim_verification.verifier import (
    ClaimVerifier
)


class EvidenceAgent:

    def __init__(self):

        self.verifier = ClaimVerifier()

    def verify(
        self,
        answer,
        evidence
    ):

        results = self.verifier.verify_claims(
            answer,
            evidence
        )

        supported = 0
        contradicted = 0
        insufficient = 0

        for result in results:

            verdict = result.get("verdict")
            if verdict == "supported" or result.get("status") == "Supported":
                supported += 1
            elif verdict == "contradicted":
                contradicted += 1
            else:
                insufficient += 1

        total = len(results)

        if total == 0:

            overall_status = "No claims"

        elif contradicted > 0:

            overall_status = "Needs Review"

        elif insufficient > 0:

            overall_status = "Needs Review"

        else:

            overall_status = "Supported"

        return {
            "agent": "Evidence Agent",
            "status": overall_status,
            "total_claims": total,
            "supported": supported,
            "contradicted": contradicted,
            "insufficient_evidence": insufficient,
            # Kept for compatibility with saved reports and consumers.
            "partially_supported": 0,
            "unsupported": contradicted + insufficient,
            "claims": results
        }
