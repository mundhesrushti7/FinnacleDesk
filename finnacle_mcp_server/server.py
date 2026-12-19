"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool accepts no arguments."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


def _read_expense_claims() -> list[dict]:
    """Read all expense claims from the CSV file.
    
    Returns a list of claim dictionaries with all fields from the CSV.
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Input: None. This tool takes no arguments. The employee is identified from the system context.
    
    Returns: a JSON list of the employee's expense claims, newest first (sorted by expense_date).
    Each claim has these fields:
    - claim_id: string, the claim identifier (e.g., "EXP-0033")
    - employee_id: string, the employee identifier (e.g., "E017")
    - expense_date: string, date in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: string, the vendor name (e.g., "The Bay Leaf")
    - category: string, expense category (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: integer, amount in rupees (e.g., 4200)
    - status: string, claim status (e.g., "pending", "approved")
    - submitted_on: string, submission date in YYYY-MM-DD format (e.g., "2026-12-08")
    
    Returns an empty list if the employee has no claims.
    """
    asker_id = asker_id_from(ctx)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    if asker_id is None:
        raise RuntimeError("get_my_expense_claims requires asker identification")
    
    # Read all claims and filter to the asker's claims only
    all_claims = _read_expense_claims()
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Sort by expense_date, newest first
    my_claims_sorted = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Format the result with 8 fields (excluding decided_by)
    result = [
        {
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),
            "status": claim["status"],
            "submitted_on": claim["submitted_on"]
        }
        for claim in my_claims_sorted
    ]
    
    return json.dumps(result, ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.
