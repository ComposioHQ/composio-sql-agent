from openai import OpenAI
from composio import Composio
from composio_openai import OpenAIProvider


def run_supabase_agent(
    composio_client: Composio[OpenAIProvider],
    openai_client: OpenAI,
    user_id: str,
    prompt: str,
):
    """
    Run the Supabase agent using composio and openai clients.
    """
    # Step 1: Fetch the list of necessary Supabase tools with Composio
    tools = composio_client.tools.get(
        user_id=user_id,
        tools=[
            "SUPABASE_LIST_ALL_PROJECTS",
            "SUPABASE_BETA_RUN_SQL_QUERY",
            "SUPABASE_CREATE_A_PROJECT"
        ]
    )
    # Step 2: Use OpenAI to generate a response based on the prompt and available tools
    response = openai_client.chat.completions.create(
        model="gpt-4.1",
        tools=tools,
        messages=[{"role": "user", "content": prompt}],
    )
    # Step 3: Handle tool calls with Composio and return the result
    result = composio_client.provider.handle_tool_calls(response=response, user_id=user_id)
    return result
