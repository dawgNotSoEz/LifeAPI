from sqlalchemy import Connection

from backend.api.analytics import report
from backend.api.consumption import findings
from backend.api.goals import progress
from intelligence.ollama.reports import Question


def evidence(db: Connection, uid: str, query: Question) -> dict:
    start, end = query.bounds()
    return {
        "metrics": report(db, uid, start, end, None),
        "review": findings(db, uid, start, end, None),
        "goals": progress(db, uid),
    }
