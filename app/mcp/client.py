class MCPClient:
    def __init__(self, server):
        self.server = server

    def call(self, intent):
        return self.server.run_analytics(intent)