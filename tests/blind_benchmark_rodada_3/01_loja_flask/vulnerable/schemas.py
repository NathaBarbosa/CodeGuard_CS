def validate_search_term(q):
    if not isinstance(q, str) or len(q) > 80:
        raise ValueError("Invalid query")
    return q.strip()
