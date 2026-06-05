import re


def validate_output(analysis: str) -> bool:
    return all(
        [
            re.search(r"Executive Summary", analysis, re.IGNORECASE),
            re.search(r"Key Findings", analysis, re.IGNORECASE),
            re.search(r"\[SOURCE_\d+\]", analysis),
        ]
    )
