from pathlib import Path
import json 
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

"""
---------------------------------------------------------------------------------------
Reading the serverConfig file to get the servers
---------------------------------------------------------------------------------------
"""
async def _getting_servers(path:str|None=""):
    """This function reads the mcpServers present in the serverConfig.json file"""
    if not path:
        base_dir = Path(__file__).resolve().parent
        path = base_dir/"serverConfig.json"
    try:
        with open(path,"r") as file:
            data = json.load(file)
            return data['mcpServers']
    except Exception as e:
        print("Error file path and the exception is:",e)

"""
---------------------------------------------------------------------------------------
Creating a agent after establishing client and getting the tools
---------------------------------------------------------------------------------------
"""
def getting_tools(path:str|None=""):
    try:
        try:
            server = asyncio.run(_getting_servers("")) # If wanted the path of the server config file can be provided from here also 
        except Exception as e:
            raise(f"Error in getting the servers from serverConfig.json file and the error is,{e}")
        try:
            client = asyncio.run(MultiServerMCPClient(server))
        except Exception as e:
            raise(f"Error in establishing the MCP Server connection, {e}")
        try:
            tools = asyncio.run(client.get_tools())
        except Exception as e:
            raise(f"Error in getting tools from the MCP server, {e}")
    except Exception as e:
        raise(f"Unkown exception occured: {e}")
    tools_by_name = {t.name:t for t in tools}
    return tools_by_name 