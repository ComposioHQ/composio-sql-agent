 # Build a simple Supabase CLI agent with Composio

With Composio's managed authentication and tool calling, it's easy to build AI agents that interact with the real world while reducing boilerplate for setup and authentication management. This guide will walk you through using the Supabase CLI agent built with `Composio` and `OpenAI`.


## Requirements

* Python 3.9+
* [UV](https://docs.astral.sh/uv/getting-started/installation/) (recommended) or pip
* Composio API key
* OpenAI API key
* Basic knowledge of OAuth


## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd composio_sql_agent/
   ```

2. Install the package:
   ```bash
   # Using UV (recommended)
   uv pip install -e .
   
   # Or using pip
   pip install -e .
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   ```

   Fill in your API keys in `.env`:
   ```dotenv
   COMPOSIO_API_KEY=your_composio_api_key
   OPENAI_API_KEY=your_openai_api_key
   COMPOSIO_USER_ID=default # Optional, defaults to "default" if not set
   ```

   For production, also set Supabase OAuth credentials:
   ```dotenv
   ENVIRONMENT=production
   SUPABASE_CLIENT_ID=your_supabase_client_id
   SUPABASE_CLIENT_SECRET=your_supabase_client_secret
   ```

## Usage

The CLI provides several commands to interact with Supabase through AI:

### Check if a connection exists
```bash
supabase-agent connection exists
```

### Create connection
```bash
supabase-agent connection create
```
This will provide a URL that you need to visit to complete the OAuth flow with Supabase.

### Check connection status
```bash
supabase-agent connection status <connection_id>
```

### Run AI agent
```bash
supabase-agent agent "List my Supabase projects"
```

### Execute SQL query
```bash
supabase-agent query <project_ref> "SELECT * FROM users LIMIT 5"
```

### Custom user ID
You can specify a custom user ID for all operations:
```bash
supabase-agent --user-id default agent "Create a users table"
```

## Quick Start

Here's a complete workflow to get started:

1. **First, create a connection:**
   ```bash
   supabase-agent connection create
   ```
   
2. **Visit the provided URL to complete OAuth authentication**

3. **Check if your connection is active:**
   ```bash
   supabase-agent connection status <connection_id>
   ```

4. **Start using the AI agent:**
   ```bash
   supabase-agent agent "List my projects"
   supabase-agent query my-project "SELECT * FROM users"
   ```

## Using Composio for managed auth and tools

Composio reduces boilerplate for building AI agents that access and use various apps. To build Supabase integration without Composio, you would have to write code to:

- Manage Supabase OAuth app
- Manage user connections
- Create tools for your agents to interact with Supabase
- Handle API authentication and token management

Using Composio simplifies all of the above to a few lines of code as shown in this CLI tool.

## Best practices

**🎯 Effective Prompts**:
- Be specific: "List all my Supabase projects and their status" works better than "show projects"
- Include context: "Run a query to get all users from my database project 'production'"
- Use natural language: The agent understands conversational requests

**🔒 User Management**:
- Use unique, consistent `user_id` values for each person (via `--user-id` flag)
- Each user maintains their own Supabase connection
- User IDs can be email addresses, usernames, or any unique identifier
- Set `COMPOSIO_USER_ID` environment variable for default user


## Troubleshooting

**Connection Issues**:
- Ensure your `.env` file has valid `COMPOSIO_API_KEY` and `OPENAI_API_KEY`
- Check if the user has completed Supabase authorization using `supabase-agent connection status <id>`
- Verify the user_id matches exactly between commands

**Authentication Errors**:
- Run `supabase-agent connection exists` to check if you have an active connection
- If no connection exists, create one with `supabase-agent connection create`
- Complete the OAuth flow by visiting the provided redirect URL

**API Limits**:
- Supabase has rate limits; the agent will handle these gracefully
- For high-volume usage, consider adding delays between requests

**Environment Issues**:
- Make sure you're using the correct `user_id` with `--user-id` flag
- Check that all required environment variables are set in your `.env` file
- For production, ensure `SUPABASE_CLIENT_ID` and `SUPABASE_CLIENT_SECRET` are set

## Commands

```bash
# Connection
supabase-agent connection exists
supabase-agent connection create
supabase-agent connection status <connection_id>

# AI Agent  
supabase-agent agent "your prompt"

# SQL Query
supabase-agent query <project_ref> "SQL query"

# Custom user
supabase-agent --user-id <user> <command>
```