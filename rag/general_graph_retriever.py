
import re

from knowledge_graph.neo4j_connection import Neo4jConnection


class GeneralGraphRetriever:
    """
    General-purpose Neo4j graph retriever for cybersecurity investigations.

    Retrieves entities relevant to a natural-language query and their
    connected graph entities.
    """

    LABEL_KEYWORDS = {
        "Vulnerability": [
            "cve", "vulnerability", "exploit", "flaw",
            "security issue", "affected product"
        ],
        "ThreatActor": [
            "threat actor", "attacker", "hacker", "apt",
            "cybercriminal", "ransomware group"
        ],
        "Malware": [
            "malware", "ransomware", "trojan", "virus",
            "backdoor", "botnet", "payload"
        ],
        "Indicator": [
            "indicator", "ioc", "indicators of compromise",
            "compromise"
        ],
        "Domain": [
            "domain", "domains", "malicious domain"
        ],
        "URL": [
            "url", "urls", "web address", "website"
        ],
        "IPAddress": [
            "ip", "ip address", "ip addresses"
        ],
        "Hostname": [
            "hostname", "hostnames", "host"
        ],
        "File": [
            "file", "files", "hash", "sha256", "md5"
        ],
        "Technique": [
            "technique", "attack technique", "mitre",
            "tactic", "ttps"
        ],
        "EmailAddress": [
            "email", "email address", "phishing"
        ],
        "Location": [
            "location", "country", "region", "geography"
        ],
        "Identity": [
            "identity", "organization", "individual"
        ],
        "CryptoWallet": [
            "crypto wallet", "cryptocurrency", "wallet"
        ],
        "Evidence": [
            "evidence", "claim", "source", "supporting evidence"
        ]
    }

    SEARCHABLE_PROPERTIES = [
        "id",
        "name",
        "description",
        "value",
        "claim",
        "source",
        "reference",
        "stix_type",
        "pattern",
        "external_id"
    ]

    def __init__(self):
        self.connection = Neo4jConnection()

    def _analyze_query(self, query):
        """
        Identify relevant entity labels and search keywords.
        """

        query_lower = str(query).lower()

        preferred_labels = []

        for label, terms in self.LABEL_KEYWORDS.items():
            if any(term in query_lower for term in terms):
                preferred_labels.append(label)

        # Extract useful terms while removing common stop words.
        stop_words = {
            "the", "a", "an", "and", "or", "is", "are",
            "was", "were", "of", "in", "on", "to", "for",
            "with", "by", "from", "about", "related", "find",
            "identify", "explain", "investigate", "show",
            "what", "which", "who", "their", "them",
            "that", "this", "these", "those", "used",
            "associated", "between", "into", "through"
        }

        words = re.findall(r"[a-zA-Z0-9_.-]+", query_lower)

        keywords = [
            word for word in words
            if len(word) > 2 and word not in stop_words
        ]

        # Preserve order and remove duplicate keywords.
        keywords = list(dict.fromkeys(keywords))

        return {
            "preferred_labels": preferred_labels,
            "keywords": keywords
        }

    def _candidate_query(self):
        """
        Cypher query for retrieving matching entities and their
        neighboring graph connections.
        """

        return """
        MATCH (node)

        WHERE
            (
                size($preferred_labels) = 0
                OR any(
                    label IN labels(node)
                    WHERE label IN $preferred_labels
                )
            )
            AND
            (
                size($specific_identifiers) = 0
                OR any(
                    identifier IN $specific_identifiers
                    WHERE any(
                        property_name IN $searchable_properties
                        WHERE node[property_name] IS NOT NULL
                            AND toLower(toString(node[property_name]))
                                CONTAINS identifier
                    )
                )
            )
            AND
            any(
                property_name IN $searchable_properties
                WHERE
                    node[property_name] IS NOT NULL
                    AND any(
                        keyword IN $keywords
                        WHERE toLower(
                            toString(node[property_name])
                        ) CONTAINS keyword
                    )
            )

        WITH node,
            1000 * CASE
                WHEN toUpper(toString(node.id)) IN $exact_ids THEN 1
                ELSE 0
            END + 100 * CASE
                WHEN any(
                    identifier IN $specific_identifiers
                    WHERE identifier IN [
                        toLower(toString(node.id)),
                        toLower(toString(node.name))
                    ]
                ) THEN 1
                ELSE 0
            END + reduce(
                score = 0,
                keyword IN $keywords |
                score +
                CASE
                    WHEN any(
                        property_name IN $searchable_properties
                        WHERE
                            node[property_name] IS NOT NULL
                            AND toLower(
                                toString(node[property_name])
                            ) CONTAINS keyword
                    )
                    THEN 1
                    ELSE 0
                END
            ) AS relevance_score

        OPTIONAL MATCH (node)-[relationship]-(connected)

        WITH
            node,
            relevance_score,
            collect(
                DISTINCT CASE
                    WHEN connected IS NULL THEN null
                    ELSE {
                        relationship: type(relationship),
                        direction: CASE
                            WHEN startNode(relationship) = node
                            THEN "OUTGOING"
                            ELSE "INCOMING"
                        END,
                        entity: labels(connected),
                        id: connected.id,
                        name: connected.name,
                        description: connected.description,
                        source: connected.source
                    }
                END
            ) AS related_entities

        RETURN
            labels(node) AS labels,
            properties(node) AS properties,
            relevance_score,
            [
                item IN related_entities
                WHERE item IS NOT NULL
            ] AS connections

        ORDER BY relevance_score DESC

        LIMIT $top_k
        """

    def retrieve(self, query, top_k=5):
        """
        Retrieve relevant cybersecurity entities and their
        graph relationships.

        Returns:
            {
                "connections": [...],
                "entity_count": int,
                "status": str
            }
        """

        if not query or not str(query).strip():
            return {
                "connections": [],
                "entity_count": 0,
                "status": "empty_query"
            }

        if not isinstance(top_k, int) or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        analysis = self._analyze_query(query)

        keywords = analysis["keywords"]
        preferred_labels = analysis["preferred_labels"]

        if not keywords:
            return {
                "connections": [],
                "entity_count": 0,
                "status": "no_search_keywords"
            }

        cypher = self._candidate_query()

        cve_ids = re.findall(
            r"\bCVE-\d{4}-\d{4,7}\b",
            str(query),
            flags=re.IGNORECASE
        )
        specific_identifiers = re.findall(
            r"\b(?:APT-?\d{1,4}|G\d{4}|T\d{4}(?:\.\d{3})?|"
            r"[a-f0-9]{32,64})\b",
            str(query),
            flags=re.IGNORECASE
        )

        try:
            with self.connection.driver.session() as session:
                result = session.run(
                    cypher,
                    keywords=keywords,
                    preferred_labels=preferred_labels,
                    searchable_properties=self.SEARCHABLE_PROPERTIES,
                    exact_ids=[value.upper() for value in cve_ids],
                    specific_identifiers=[value.lower() for value in specific_identifiers],
                    top_k=top_k
                )

                entities = []
                for record in result:
                    properties = dict(record["properties"] or {})
                    labels = list(record["labels"] or [])
                    entity_id = properties.get("id")
                    name = properties.get("name")
                    description = properties.get("description")
                    normalized_query = " ".join(
                        re.findall(r"[a-z0-9]+", str(query).lower())
                    )
                    normalized_name = " ".join(
                        re.findall(r"[a-z0-9]+", str(name or "").lower())
                    )
                    query_words = set(normalized_query.split())
                    name_words = set(normalized_name.split())
                    name_match_score = (
                        len(query_words & name_words) / len(name_words)
                        if name_words else 0.0
                    )
                    exact_id_match = bool(
                        entity_id and any(
                            str(entity_id).casefold() == value.casefold()
                            for value in cve_ids
                        )
                    )
                    identifier_match = any(
                        identifier.lower() in " ".join(
                            str(properties.get(key) or "").lower()
                            for key in ("id", "name", "external_id")
                        )
                        for identifier in specific_identifiers
                    )

                    # Keep a single normalized entity contract for the
                    # context builder and retrieval grader. Retain raw Neo4j
                    # properties for auditability and backward compatibility.
                    entities.append({
                        "entity_id": entity_id,
                        "entity_name": name,
                        "entity_type": labels,
                        "entity_description": description,
                        "source": properties.get("source"),
                        "name_match_score": round(name_match_score, 4),
                        "exact_id_match": exact_id_match,
                        "identifier_match": identifier_match,
                        "relevance_score": record["relevance_score"],
                        "properties": properties,
                        "connections": record["connections"]
                    })

            entities.sort(
                key=lambda item: (
                    item["exact_id_match"],
                    item["identifier_match"],
                    item["name_match_score"],
                    item["relevance_score"]
                ),
                reverse=True
            )
            entities = entities[:top_k]
        except Exception as exc:
            return {
                "connections": [],
                "entity_count": 0,
                "status": "error",
                "error_type": type(exc).__name__,
                "message": str(exc)
            }

        return {
            "connections": entities,
            "entity_count": len(entities),
            "status": (
                "success" if entities
                else "no_matching_entities"
            )
        }

    def close(self):
        """
        Close the Neo4j connection.
        """

        if self.connection:
            self.connection.close()
