"""
Composio actions for the supabase server.
"""

from composio import Composio
from composio_openai import OpenAIProvider


def composio_execute_supabase_query(
    composio_client: Composio[OpenAIProvider],
    user_id: str,
    ref: str,
    query: str,
):
    """
    Execute a Supabase query for a given user id and query.
    """
    # Executes a Supabase query.
    result = composio_client.tools.execute(
        user_id=user_id, slug="SUPABASE_BETA_RUN_SQL_QUERY", arguments={"ref": ref, "query": query}
    )
    return result

