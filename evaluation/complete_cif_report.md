# Complete CIF End-to-End Evaluation

**Total queries:** 50

## Execution Performance

```json
{
  "successful": 26,
  "insufficient_evidence": 24,
  "failed": 0,
  "success_rate_percent": 52.0,
  "mean_latency_ms": 8259.884442001348,
  "median_latency_ms": 7852.721000017482,
  "p95_latency_ms": 10858.905200002482
}
```

## Retrieval Performance

```json
{
  "scope": "Ranked semantic evidence returned by complete CIF; unranked graph context is not treated as ranked evidence.",
  "evaluated_queries": 50,
  "queries_with_ranked_evidence": 50,
  "precision_at_5": 0.004,
  "recall_at_5": 0.02,
  "mrr": 0.005,
  "ndcg_at_5": 0.00861353116146786,
  "hit_rate_at_5": 0.02
}
```

## Adaptive Retrieval

```json
{
  "average_attempts": 2,
  "accepted_on_first_attempt": 25,
  "required_multiple_attempts": 25,
  "rejected": 24,
  "final_decision_distribution": {
    "accept": 25,
    "reject": 24,
    "accept_with_review": 1
  }
}
```

## Claim Verification (Internal Heuristic)

```json
{
  "total_claims": 192,
  "status_distribution": {
    "Supported": 161,
    "Unsupported": 8,
    "Partially Supported": 23
  },
  "warning": "Internal heuristic verifier outputs, not independently annotated factual accuracy."
}
```

## Multi-Agent Verification

```json
{
  "evidence_agent": {
    "Needs Review": 8,
    "Supported": 8,
    "Partially Supported": 10
  },
  "graph_agent": {
    "Supported": 25,
    "No Graph Entities": 1
  },
  "consistency_agent": {
    "Consistent": 24,
    "Inconsistent": 1,
    "Needs Review": 1
  },
  "consensus": {
    "Needs Review": 18,
    "Verified": 8
  }
}
```

## Belief and Hypothesis

```json
{
  "total_beliefs": 25,
  "belief_status_distribution": {
    "simulation_proposed": 17,
    "simulation_supported": 8
  },
  "total_hypotheses": 25,
  "hypothesis_status_distribution": {
    "needs_review": 17,
    "verified": 8
  },
  "total_belief_revisions": 25,
  "simulation_belief_revisions": 25
}
```

## Simulation

```json
{
  "queries_with_simulation": 26,
  "completed_simulations": 26,
  "hypothesis_evaluation_status_distribution": {
    "proposed": 17,
    "supported": 8
  }
}
```

## Decision Engine

```json
{
  "decision_status_distribution": {
    "review": 18,
    "proceed": 8
  },
  "risk_level_distribution": {
    "medium": 18,
    "high": 8
  }
}
```

## Limitations

- Claim verification is heuristic and is not independently human-annotated factual accuracy.
- Belief transition accuracy requires independently annotated expected transitions.
- Retrieval metrics use ranked semantic evidence; unranked graph context is excluded.
- Interpret zero retrieval scores alongside the ranked-evidence count.
- Results reflect the current dataset, implementation, and runtime environment.

## Per-query Results

| Query | Status | Latency ms | Ranked evidence | Consensus | Decision |
|---|---|---:|---:|---|---|
| Investigate CVE-2026-0544. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 26223.82 | 8 | Needs Review | review |
| Investigate CVE-2026-21428. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 10858.91 | 8 | Verified | proceed |
| Investigate CVE-2026-21436. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 10280.95 | 8 | Needs Review | review |
| Investigate CVE-2026-21437. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9417.76 | 8 | Needs Review | review |
| Investigate CVE-2026-0546. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9040.64 | 8 | Needs Review | review |
| Investigate CVE-2026-0547. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9879.04 | 8 | Needs Review | review |
| Investigate CVE-2026-0565. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 10248.11 | 8 | Needs Review | review |
| Investigate CVE-2026-0566. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9478.95 | 8 | Needs Review | review |
| Investigate CVE-2026-0567. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 8826.72 | 8 | Verified | proceed |
| Investigate CVE-2026-0568. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9271.63 | 8 | Needs Review | review |
| Investigate CVE-2026-21429. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 8381.25 | 8 | Needs Review | review |
| Investigate CVE-2026-0569. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 8501.51 | 8 | Needs Review | review |
| Investigate CVE-2026-0570. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 8938.80 | 8 | Needs Review | review |
| Investigate CVE-2026-21430. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 9368.69 | 8 | Needs Review | review |
| Investigate CVE-2026-21431. Explain the vulnerability, affected component, attack vector, impact, and supporting evidence. | success | 8607.98 | 8 | Needs Review | review |
| Assess CVE-2026-86950 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 7871.60 | 8 | Needs Review | review |
| Assess CVE-2026-88772 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8512.40 | 8 | Verified | proceed |
| Assess CVE-2026-88771 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 7833.84 | 8 | Verified | proceed |
| Assess CVE-2026-67279 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8097.14 | 8 | Needs Review | review |
| Assess CVE-2026-65660 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8570.26 | 8 | Needs Review | review |
| Assess CVE-2026-87902 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8218.22 | 8 | Verified | proceed |
| Assess CVE-2026-5430 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 9215.70 | 8 | Verified | proceed |
| Assess CVE-2026-71362 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8314.67 | 8 | Verified | proceed |
| Assess CVE-2026-93952 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8599.66 | 8 | Verified | proceed |
| Assess CVE-2026-94127 listed in the CISA Known Exploited Vulnerabilities catalog. Summarize the affected vendor/product, vulnerability, exploitation status, and remediation guidance. | success | 8699.37 | 8 | Needs Review | review |
| Analyze the MITRE ATT&CK technique Extra Window Memory Injection. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6556.37 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Scheduled Task. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6553.29 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Socket Filters. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6517.11 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Indicator Removal from Tools. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6531.43 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Archive via Utility. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6580.08 | 8 |  |  |
| Analyze the MITRE ATT&CK technique VNC. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6475.68 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Windows Management Instrumentation. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6605.00 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Exploitation for Defense Impairment. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6546.42 | 8 |  |  |
| Analyze the MITRE ATT&CK technique Malicious Shell Modification. Describe its behavior, execution method, and how defenders can detect or mitigate it. | success | 14584.70 | 8 | Needs Review | review |
| Analyze the MITRE ATT&CK technique Screen Capture. Describe its behavior, execution method, and how defenders can detect or mitigate it. | insufficient_evidence | 6460.47 | 8 |  |  |
| Investigate the malware HDoor. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6578.33 | 8 |  |  |
| Investigate the malware TrickBot. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6568.06 | 8 |  |  |
| Investigate the malware cd00r. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6536.69 | 8 |  |  |
| Investigate the malware PowerDuke. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6522.38 | 8 |  |  |
| Investigate the malware EKANS. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6562.00 | 8 |  |  |
| Investigate the malware BLINDINGCAN. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6532.28 | 8 |  |  |
| Investigate the malware Ninja. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6574.97 | 8 |  |  |
| Investigate the malware Pikabot. Summarize its capabilities, behavior, and relationships to known cyber threats. | insufficient_evidence | 6559.88 | 8 |  |  |
| Profile the threat actor APT38. Summarize its known operations, targeting, and associated techniques or malware. | insufficient_evidence | 6527.33 | 8 |  |  |
| Profile the threat actor Indrik Spider. Summarize its known operations, targeting, and associated techniques or malware. | insufficient_evidence | 6613.77 | 8 |  |  |
| Profile the threat actor NEODYMIUM. Summarize its known operations, targeting, and associated techniques or malware. | insufficient_evidence | 6537.37 | 8 |  |  |
| Profile the threat actor BlackByte. Summarize its known operations, targeting, and associated techniques or malware. | insufficient_evidence | 6582.51 | 8 |  |  |
| Investigate the cyber campaign Operation Dream Job. Summarize its objectives, targets, and documented techniques or threat-actor relationships. | insufficient_evidence | 6546.31 | 8 |  |  |
| Investigate the cyber campaign KV Botnet Activity. Summarize its objectives, targets, and documented techniques or threat-actor relationships. | insufficient_evidence | 6510.50 | 8 |  |  |
| Investigate the cyber campaign FrostyGoop Incident. Summarize its objectives, targets, and documented techniques or threat-actor relationships. | insufficient_evidence | 6573.66 | 8 |  |  |
