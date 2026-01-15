import streamlit as st # type: ignore
import pandas as pd
from app.agent.analytics_agent import analytics_agent
from app.mcp.server import SnowflakeMCPServer
from app.mcp.client import MCPClient





server = SnowflakeMCPServer()
client = MCPClient(server)

st.title("📊 BI Analytics Copilot")

q = st.text_input("Ask question")

if st.button("Run"):
    result = analytics_agent(q, client)
    if isinstance(result, list):
        st.dataframe(pd.DataFrame(result))
    else:
        st.warning(result)


