"""
MongoDB MCP Server Setup Utility

This script helps configure and test the MongoDB MCP server integration.
It provides guidance for both stdio and HTTP transport modes.
"""

import asyncio
import os
import subprocess
import sys
from pathlib import Path

# Add parent dir to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    MONGODB_MCP_TRANSPORT,
    MONGODB_MCP_CONNECTION_STRING,
    MONGODB_MCP_HTTP_HOST,
    MONGODB_MCP_HTTP_PORT,
)


def print_header(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}\n")


def check_nodejs() -> bool:
    """Check if Node.js and npm are installed."""
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"✓ Node.js installed: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("✗ Node.js not found. Please install Node.js v20.19.0+ from https://nodejs.org/")
    return False


def check_mongodb_connection() -> bool:
    """Test MongoDB connection string."""
    if not MONGODB_MCP_CONNECTION_STRING:
        print("✗ MDB_MCP_CONNECTION_STRING not configured in .env")
        return False
    
    try:
        from pymongo import MongoClient
        client = MongoClient(MONGODB_MCP_CONNECTION_STRING, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print(f"✓ MongoDB connection successful")
        return True
    except Exception as e:
        print(f"✗ MongoDB connection failed: {e}")
        return False


def setup_stdio_transport() -> None:
    """Guide for setting up stdio transport."""
    print_header("MongoDB MCP - Stdio Transport Setup")
    
    print("The stdio transport spawns the MCP server as a subprocess.")
    print("This is the recommended approach for SDK integration.\n")
    
    print("Prerequisites:")
    print("  • Node.js v20.19.0+ installed")
    print("  • MDB_MCP_CONNECTION_STRING configured in .env")
    print("  • mcp and langchain-mcp-adapters packages installed\n")
    
    if not check_nodejs():
        return
    
    if not check_mongodb_connection():
        print("\nFix your MongoDB connection string and try again.")
        return
    
    print("\n✓ All prerequisites met!")
    print("\nTo use the MCP server in your code:")
    print("  1. Ensure MONGODB_MCP_TRANSPORT='stdio' in .env (default)")
    print("  2. The agent will automatically spawn the server when needed")
    print("  3. No need to start the server manually\n")
    
    print("Example usage in your agent code:")
    print("  mcp_tools = await orchestrator._load_mongodb_mcp_tools()")
    print("  # Server starts automatically via stdio\n")


def setup_http_transport() -> None:
    """Guide for setting up HTTP transport."""
    print_header("MongoDB MCP - HTTP Transport Setup")
    
    print("The HTTP transport connects to a pre-running server.")
    print("Use this if you prefer to manage the server separately.\n")
    
    print("Prerequisites:")
    print("  • Node.js v20.19.0+ installed")
    print("  • MDB_MCP_CONNECTION_STRING configured in .env")
    print("  • MONGODB_MCP_TRANSPORT='http' in .env")
    print("  • MONGODB_MCP_HTTP_HOST and MONGODB_MCP_HTTP_PORT configured\n")
    
    if not check_nodejs():
        return
    
    if not check_mongodb_connection():
        print("\nFix your MongoDB connection string and try again.")
        return
    
    print("\n✓ All prerequisites met!")
    print("\nTo use HTTP transport:")
    print(f"  1. Start the MCP server in a separate terminal:")
    print(f"     mongodb-mcp-server --transport http --httpPort {MONGODB_MCP_HTTP_PORT} --readOnly\n")
    print("  2. Ensure MONGODB_MCP_TRANSPORT='http' in .env")
    print(f"  3. Ensure MONGODB_MCP_HTTP_HOST={MONGODB_MCP_HTTP_HOST}")
    print(f"  4. Ensure MONGODB_MCP_HTTP_PORT={MONGODB_MCP_HTTP_PORT}\n")
    
    print("Then run your agent code - it will connect to the running server.\n")


def test_mcp_connection() -> None:
    """Test MCP server connection."""
    print_header("Test MongoDB MCP Connection")
    
    if not check_mongodb_connection():
        print("MongoDB connection failed. Cannot test MCP server.")
        return
    
    async def _test():
        from agents.welfare_verification import WelfareVerificationOrchestrator
        
        print("Attempting to load MongoDB MCP tools...")
        orchestrator = WelfareVerificationOrchestrator()
        tools = await orchestrator._load_mongodb_mcp_tools()
        
        if tools:
            print(f"\n✓ Successfully loaded {len(tools)} MCP tools!")
            print("\nAvailable tools:")
            for tool in tools[:5]:  # Show first 5
                tool_name = getattr(tool, 'name', 'unknown')
                print(f"  • {tool_name}")
            if len(tools) > 5:
                print(f"  ... and {len(tools) - 5} more")
        else:
            print("\n✗ No MCP tools loaded.")
            if MONGODB_MCP_TRANSPORT == "stdio":
                print("Ensure Node.js is installed and 'npx' is available.")
            else:
                print(f"Ensure server is running at {MONGODB_MCP_HTTP_HOST}:{MONGODB_MCP_HTTP_PORT}")
    
    try:
        asyncio.run(_test())
    except Exception as e:
        print(f"\n✗ Error during test: {e}")


def show_env_example() -> None:
    """Show example .env configuration."""
    print_header(".env Configuration Example")
    
    print("Add these variables to your .env file:\n")
    print("# MongoDB connection string")
    print('MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/database')
    print('MDB_MCP_CONNECTION_STRING=mongodb+srv://user:pass@cluster.mongodb.net/database\n')
    print("# MCP transport: 'stdio' (recommended) or 'http'")
    print('MONGODB_MCP_TRANSPORT=stdio\n')
    print("# HTTP transport settings (only if MONGODB_MCP_TRANSPORT=http)")
    print('MONGODB_MCP_HTTP_HOST=127.0.0.1')
    print('MONGODB_MCP_HTTP_PORT=3001\n')
    print("# Optional: MongoDB Atlas administrative credentials")
    print("# (only if you need admin tools)")
    print('# MDB_MCP_API_CLIENT_ID=your_client_id')
    print('# MDB_MCP_API_CLIENT_SECRET=your_client_secret\n')


def main() -> None:
    """Main setup menu."""
    print_header("MongoDB MCP Server Setup Assistant")
    
    print("Current configuration:")
    print(f"  Transport: {MONGODB_MCP_TRANSPORT}")
    print(f"  Connection: {MONGODB_MCP_CONNECTION_STRING[:50]}..." if MONGODB_MCP_CONNECTION_STRING else "  Connection: NOT SET")
    print()
    
    print("What would you like to do?\n")
    print("  1. Setup stdio transport (recommended)")
    print("  2. Setup HTTP transport")
    print("  3. Test MCP connection")
    print("  4. Show .env example")
    print("  5. Exit\n")
    
    choice = input("Enter your choice (1-5): ").strip()
    
    if choice == "1":
        setup_stdio_transport()
    elif choice == "2":
        setup_http_transport()
    elif choice == "3":
        test_mcp_connection()
    elif choice == "4":
        show_env_example()
    elif choice == "5":
        print("Goodbye!")
        return
    else:
        print("Invalid choice. Please try again.")
        return main()
    
    # Offer to return to menu
    input("\nPress Enter to return to menu...")
    main()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(0)
