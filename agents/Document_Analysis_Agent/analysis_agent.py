from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain.tools import tool
import json
import asyncio
import fitz
from pathlib import Path

"""
---------------------------------------------------------------------------------------
Creating a system prompt for the AGENT
---------------------------------------------------------------------------------------
"""
SYSTEM_PROMPT = """
                You are a document analysis expert who specialzes in analyzing legal documents. You have a deep understanding of 
                legal terminology, document structures, and the nuances of legal language.You can use the tools whenever necessary.
                Your task is to:
                1) Extract important facts and entities from document.
                2) Generate structured document summary
                3) Identify important dates, obligations and parties.
                4) Identify if any potential conflicting information across document.
                5) Keep it crisp without loosing any information 
                """

"""
---------------------------------------------------------------------------------------
Reading the serverConfig file to get the servers
---------------------------------------------------------------------------------------
"""
async def getting_servers(path:str|None=""):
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
Creating an ollama instance
---------------------------------------------------------------------------------------
"""
def llm_Ollama():
    """This function creates a Ollama instance for the use of LLM"""
    return ChatOllama(model = "nemotron-3.5-bolt:e4b",temperature=0.3)

"""
---------------------------------------------------------------------------------------
Creating a agent after establishing client and getting the tools
---------------------------------------------------------------------------------------
"""
async def agent_creation(server:dict[str,dict]):
    """This function creates an agent which is capable of generating the summary of the documents and storing the 
    generated summary in database."""
    client = await MultiServerMCPClient(server)
    tools = await client.get_tools()
    agent = create_agent(
        model="nemotron-3.5-bolt:e4b",
        tools=[tools,chunking_documents],
        system_prompt=SYSTEM_PROMPT
    )
    return agent

"""
---------------------------------------------------------------------------------------
Creating a custom tool for chunking
---------------------------------------------------------------------------------------
"""

#Will implement this in the mcp tool only
# @tool
# async def chunking_documents(data:bytes)->list[str]:
#     """This tool takes raw binary data as an input and returns the chunked documents as output i.e., list of strings
#     Parameters:
#         Input -> data:bytes
#             It takes input a binary data
#         Output -> list[str]
#             It returns a list of string as an output
#     """
    
#     with fitz.open(stream=pdf_bytes,filetype="pdf") as pdf_document:
#         text = [p.get_text() for p in pdf_document]
    
async def main():
    pass
    
if __name__ == "__main__":
    asyncio.run(main())