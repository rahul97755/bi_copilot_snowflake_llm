from app.agent.analytics_agent import analytics_agent
from app.mcp.server import SnowflakeMCPServer
from app.mcp.client import MCPClient
from app.config.settings import load_env


def run():
    # Load environment variables
    load_env()

    # Initialize MCP backend
    server = SnowflakeMCPServer()
    client = MCPClient(server)

    print("🚀 MCP Analytics Engine (CLI Mode)")
    print("Type 'exit' to quit\n")

    while True:
        question = input("❓ Ask analytics question: ")

        if question.lower() in ("exit", "quit"):
            print("👋 Exiting")
            break

        result = analytics_agent(question, client)
        print("\n📊 RESULT:")
        print(result)
        print("-" * 50)


if __name__ == "__main__":
    run()
