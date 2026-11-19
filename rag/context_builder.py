def build_context(result):

    if not result:
        return "No relevant evidence was retrieved."

    context = []
    rendered_evidence_ids = set()

    if result.get("cve"):
        context.append(f"CVE: {result['cve']}")

    if result.get("description"):
        context.append(f"Description: {result['description']}")

    if result.get("products"):
        context.append("\nAffected Products:")
        for product in result["products"]:
            vendor = product.get("vendor", "")
            name = product.get("product", "")
            if vendor or name:
                context.append(f"- {vendor} {name}".strip())

    if result.get("evidence"):
        context.append("\nGraph Evidence:")
        for evidence in result["evidence"]:
            evidence_id = evidence.get("id")
            if evidence_id and evidence_id in rendered_evidence_ids:
                continue
            if evidence_id:
                rendered_evidence_ids.add(evidence_id)
            context.append(
                f"- Evidence ID: {evidence.get('id') or 'Not recorded'}; "
                f"Source: {evidence.get('source', 'Unknown')}; "
                f"Claim: {evidence.get('claim', '')}"
            )

    if result.get("semantic_evidence"):
        context.append("\nSemantic Evidence (vector search):")
        for item in result["semantic_evidence"]:
            evidence_id = item.get("id")
            if evidence_id and evidence_id in rendered_evidence_ids:
                continue
            if evidence_id:
                rendered_evidence_ids.add(evidence_id)
            entities = item.get("entities") or []
            entity_names = [
                entity.get("name") or entity.get("id")
                for entity in entities
                if entity.get("name") or entity.get("id")
            ]
            context.append(
                f"- Evidence ID: {item.get('id') or 'Not recorded'}; "
                f"Similarity: {item.get('similarity', 0):.4f}; "
                f"Source: {item.get('source') or 'Unknown'}; "
                f"STIX type: {item.get('stix_type') or 'Unknown'}; "
                f"Source type: {item.get('source_type') or 'Unknown'}; "
                f"Confidence: {item.get('confidence')}; "
                f"Claim: {item.get('claim') or ''}; "
                f"Reference: {item.get('reference') or 'N/A'}; "
                f"Related entities: {', '.join(entity_names)}"
            )

    if result.get("connections"):
        context.append("\nConnected Graph Entities:")
        for connection in result["connections"]:
            context.append(
                f"- {connection.get('relationship')}: "
                f"{connection.get('name') or connection.get('id')}"
            )

    if result.get("graph_entities"):
        context.append("\nKnowledge Graph Matches:")
        for entity in result["graph_entities"]:
            labels = entity.get("entity_type") or []
            if isinstance(labels, str):
                labels = [labels]
            context.append(
                f"- Entity: {entity.get('entity_name') or entity.get('entity_id')}; "
                f"ID: {entity.get('entity_id') or 'N/A'}; "
                f"Type: {', '.join(labels) or 'Unknown'}; "
                f"Source: {entity.get('source') or 'Not recorded'}; "
                f"Exact ID match: {entity.get('exact_id_match', False)}; "
                f"Specific identifier match: {entity.get('identifier_match', False)}; "
                f"Name match score: {entity.get('name_match_score', 0)}; "
                f"Description: {entity.get('entity_description') or 'Not available'}"
            )
            for relationship in entity.get("connections") or []:
                connected = relationship.get("name") or relationship.get("id")
                if relationship.get("relationship") and connected:
                    context.append(
                        f"  - {relationship.get('relationship')} "
                        f"{relationship.get('direction', '').lower()}: {connected}"
                    )

    return "\n".join(context)
