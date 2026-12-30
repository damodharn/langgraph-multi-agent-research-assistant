from state import SearchResult


def remove_duplicates(findings: list[SearchResult]) -> list[SearchResult]:
    seen = set()
    unique = []
    for record in findings:
        key = (record["question"], record["url"])
        if key not in seen:
            seen.add(key)
            unique.append(record)
    return unique
