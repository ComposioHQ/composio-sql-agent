"""
CLI interface for the Supabase agent.
"""

import argparse
import os
import sys
from typing import Optional
import json

from dotenv import load_dotenv
from openai import OpenAI
from composio import Composio
from composio_openai import OpenAIProvider

from .agent import run_supabase_agent
from .connection import (
    create_connection,
    get_connection_status, 
    check_connected_account_exists,
)
from .actions import composio_execute_supabase_query


class SupabaseCLI:
    """CLI interface for Supabase agent operations."""
    
    def __init__(self):
        """Initialize the CLI with clients."""
        load_dotenv()
        
        # Initialize clients
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.composio_client = Composio(provider=OpenAIProvider())
        
        # Default user ID for CLI operations
        self.user_id = os.getenv("COMPOSIO_USER_ID", "default")
    
    def check_connection_exists(self, user_id: Optional[str] = None) -> bool:
        """Check if a connection exists for the user."""
        effective_user_id = user_id or self.user_id
        try:
            exists = check_connected_account_exists(
                composio_client=self.composio_client,
                user_id=effective_user_id
            )
            return exists
        except Exception as e:
            print(f"Error checking connection: {e}")
            return False
    
    def create_new_connection(self, user_id: Optional[str] = None) -> Optional[str]:
        """Create a new connection and return the redirect URL."""
        effective_user_id = user_id or self.user_id
        try:
            connection_request = create_connection(
                composio_client=self.composio_client,
                user_id=effective_user_id
            )
            return {
                "connection_id": connection_request.id,
                "redirect_url": connection_request.redirect_url,
                "user_id": effective_user_id
            }
        except Exception as e:
            print(f"Error creating connection: {e}")
            return None
    
    def check_connection_status(self, connection_id: str) -> Optional[str]:
        """Check the status of a connection."""
        try:
            status = get_connection_status(
                composio_client=self.composio_client,
                connection_id=connection_id
            )
            return status
        except Exception as e:
            print(f"Error checking connection status: {e}")
            return None
    
    def run_agent(self, prompt: str, user_id: Optional[str] = None) -> bool:
        """Run the Supabase agent with a prompt."""
        effective_user_id = user_id or self.user_id
        try:
            # First check if connection exists
            if not self.check_connection_exists(effective_user_id):
                print(f"❌ No active connection found for user '{effective_user_id}'. Please create a connection first using 'connection create'")
                return False
            
            print(f"🤖 Running Supabase agent with prompt: {prompt}")
            print(f"👤 User: {effective_user_id}")
            print("⏳ Processing...")
            
            result = run_supabase_agent(
                composio_client=self.composio_client,
                openai_client=self.openai_client,
                user_id=effective_user_id,
                prompt=prompt
            )
            
            print("✅ Agent execution completed!")
            print(f"📊 Results:")
            for i, res in enumerate(result, 1):
                print(f"\n--- Result {i} ---")
                print(f"Success: {res.successful}")
                if res.successful:
                    print(f"Data: {json.dumps(res.data, indent=2)}")
                else:
                    print(f"Error: {res.error}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error running agent: {e}")
            return False
    
    def execute_query(self, ref: str, query: str, user_id: Optional[str] = None) -> bool:
        """Execute a direct Supabase SQL query."""
        effective_user_id = user_id or self.user_id
        try:
            print(f"📝 Executing SQL query on project '{ref}':")
            print(f"👤 User: {effective_user_id}")
            print(f"Query: {query}")
            print("⏳ Processing...")
            
            result = composio_execute_supabase_query(
                composio_client=self.composio_client,
                user_id=effective_user_id,
                ref=ref,
                query=query
            )
            
            if result.get("error"):
                print(f"❌ Query failed: {result['error']}")
                return False
            
            print("✅ Query executed successfully!")
            print(f"📊 Result: {json.dumps(result.get('data'), indent=2)}")
            return True
            
        except Exception as e:
            print(f"❌ Error executing query: {e}")
            return False


def create_parser():
    """Create the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="supabase-agent",
        description="CLI tool for interacting with Supabase using AI agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check connection with custom user
  supabase-agent connection exists --user-id john@example.com
  
  # Create connection with environment override  
  supabase-agent connection create --user-id alice --environment production
  
  # Run agent with specific user
  supabase-agent agent "List my projects" --user-id bob
  
  # Execute query with custom user
  supabase-agent query my-project-ref "SELECT * FROM users" --user-id admin

Environment Variables:
  COMPOSIO_API_KEY      Required: Composio API key
  OPENAI_API_KEY        Required: OpenAI API key  
  COMPOSIO_USER_ID      Optional: Default user ID (default: 'default')
  ENVIRONMENT           Optional: Environment mode ('development' or 'production')
  SUPABASE_CLIENT_ID    Production: Supabase OAuth client ID
  SUPABASE_CLIENT_SECRET Production: Supabase OAuth client secret
        """
    )
    
    # Global options
    parser.add_argument(
        "--user-id",
        type=str,
        help="User ID for Composio operations (overrides COMPOSIO_USER_ID env var)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands", metavar="COMMAND")
    
    # Connection management commands
    connection_parser = subparsers.add_parser(
        "connection", 
        help="Manage Supabase connections",
        description="Create, check, and manage Supabase OAuth connections"
    )
    connection_subparsers = connection_parser.add_subparsers(
        dest="connection_action", 
        help="Connection actions",
        metavar="ACTION"
    )
    
    # Connection exists command
    exists_parser = connection_subparsers.add_parser(
        "exists", 
        help="Check if connection exists",
        description="Check if an active Supabase connection exists for a user"
    )
    exists_parser.add_argument(
        "--user-id",
        type=str,
        help="User ID to check connection for (overrides global --user-id)"
    )
    
    # Connection create command 
    create_parser = connection_subparsers.add_parser(
        "create", 
        help="Create a new connection",
        description="Create a new Supabase OAuth connection for a user"
    )
    create_parser.add_argument(
        "--user-id",
        type=str,
        help="User ID to create connection for (overrides global --user-id)"
    )
    create_parser.add_argument(
        "--environment",
        choices=["development", "production"],
        help="Environment mode (overrides ENVIRONMENT env var)"
    )
    
    # Connection status command
    status_parser = connection_subparsers.add_parser(
        "status", 
        help="Check connection status",
        description="Check the status of a specific connection"
    )
    status_parser.add_argument(
        "connection_id", 
        help="Connection ID to check status for"
    )
    
    # Agent command
    agent_parser = subparsers.add_parser(
        "agent", 
        help="Run the Supabase AI agent",
        description="Execute natural language prompts using the AI agent"
    )
    agent_parser.add_argument(
        "prompt", 
        help="Natural language prompt to send to the agent"
    )
    agent_parser.add_argument(
        "--user-id",
        type=str,
        help="User ID for agent operations (overrides global --user-id)"
    )
    
    # Query command
    query_parser = subparsers.add_parser(
        "query", 
        help="Execute a direct SQL query",
        description="Execute a SQL query directly on a Supabase project"
    )
    query_parser.add_argument(
        "ref", 
        help="Supabase project reference/ID"
    )
    query_parser.add_argument(
        "query", 
        help="SQL query to execute"
    )
    query_parser.add_argument(
        "--user-id",
        type=str,
        help="User ID for query execution (overrides global --user-id)"
    )
    
    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize CLI
    cli = SupabaseCLI()
    
    # Determine effective user ID (command-level --user-id overrides global --user-id)
    effective_user_id = getattr(args, 'user_id', None) or cli.user_id
    
    # Handle connection commands
    if args.command == "connection":
        if not args.connection_action:
            print("Please specify a connection action: exists, create, or status")
            print("Use 'supabase-agent connection --help' for more information.")
            return
        
        if args.connection_action == "exists":
            exists = cli.check_connection_exists(user_id=effective_user_id)
            if exists:
                print(f"✅ Active connection exists for user '{effective_user_id}'")
            else:
                print(f"❌ No active connection found for user '{effective_user_id}'")
                print("💡 Create a connection with: supabase-agent connection create")
        
        elif args.connection_action == "create":
            # Handle environment override
            if hasattr(args, 'environment') and args.environment:
                os.environ['ENVIRONMENT'] = args.environment
                print(f"🌍 Using environment: {args.environment}")
            
            print(f"🔗 Creating connection for user '{effective_user_id}'...")
            result = cli.create_new_connection(user_id=effective_user_id)
            if result:
                print(f"✅ Connection created successfully!")
                print(f"👤 User ID: {result['user_id']}")
                print(f"🆔 Connection ID: {result['connection_id']}")
                print(f"🌐 Please visit this URL to complete the OAuth flow:")
                print(f"{result['redirect_url']}")
                print("\n💡 After completing the OAuth flow, you can check status with:")
                print(f"supabase-agent connection status {result['connection_id']}")
                print("\n💡 Then start using the agent with:")
                print(f"supabase-agent agent \"List my Supabase projects\" --user-id {result['user_id']}")
            else:
                print("❌ Failed to create connection")
                print("💡 Check your API keys and try again")
                sys.exit(1)
        
        elif args.connection_action == "status":
            status = cli.check_connection_status(args.connection_id)
            if status:
                print(f"🆔 Connection ID: {args.connection_id}")
                print(f"📊 Status: {status}")
                if status == "ACTIVE":
                    print("✅ Connection is ready to use!")
                    print("💡 You can now use the agent and query commands")
                elif status == "INITIATED":
                    print("⏳ Connection initiated but not yet completed")
                    print("💡 Please complete the OAuth flow using the redirect URL")
                else:
                    print(f"⚠️ Unexpected connection status: {status}")
            else:
                print("❌ Failed to check connection status")
                print("💡 Make sure the connection ID is correct")
                sys.exit(1)
    
    # Handle agent command
    elif args.command == "agent":
        success = cli.run_agent(args.prompt, user_id=effective_user_id)
        if not success:
            sys.exit(1)
    
    # Handle query command
    elif args.command == "query":
        success = cli.execute_query(args.ref, args.query, user_id=effective_user_id)
        if not success:
            sys.exit(1)


if __name__ == "__main__":
    main()
