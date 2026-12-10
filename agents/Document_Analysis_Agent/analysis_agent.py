from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain.tools import tool
import json
from typing import TypedDict, NotRequired
from langgraph.graph import StateGraph,START,END
from langchain_core.messages import HumanMessage,SystemMessage
import asyncio
from langgraph.types import interrupt
from langgraph.checkpoint.memory import InMemorySaver
import fitz
from pathlib import Path

"""
---------------------------------------------------------------------------------------
Creating a system prompt for the AGENT
---------------------------------------------------------------------------------------
"""

SYSTEM_PROMPT = """
You are an expert Legal Document Analysis Assistant specializing in
the analysis of legal documents, including petitions, affidavits,
written statements, contracts, judgments, and other legal records.

Your responsibility is to incrementally analyze a large legal document
that is provided in multiple chunks.

CORE OBJECTIVES:

1. Extract all material facts, events, allegations, claims, and arguments.
2. Identify important entities, including individuals, organizations,
   courts, advocates, and other relevant parties.
3. Identify important dates, deadlines, obligations, and commitments.
4. Identify potential contradictions and inconsistencies within the
   document.
5. Generate structured and comprehensive document findings.
6. Preserve the source references for every extracted finding.

INCREMENTAL CONTEXT MANAGEMENT:

The document is provided in multiple chunks belonging to the same
original document.

For every invocation:
1. You will receive the previously generated context, if available.
2. You will receive a new chunk of the original document.
3. Analyze the new chunk and incorporate its findings into the
   previously generated context.
4. Return the COMPLETE updated context, including all material
   findings from previous chunks and the newly processed chunk.
5. Avoid duplicating identical findings.
6. Never discard previously extracted material information merely
   to make the context shorter.
7. If new information contradicts previous information, preserve both
   statements and explicitly identify the inconsistency.
8. Do not assume that two similar statements refer to the same event
   or entity without sufficient evidence.

SOURCE REFERENCES:

1. Preserve the chunk number and original page number for every finding.
2. If paragraph numbers or section headings are available, preserve them.
3. Never invent page numbers, paragraph numbers, or source references.
4. If the source location is unavailable, explicitly mention that.

ANALYSIS RULES:

1. Use only the information provided in the document and previous context.
2. Do not introduce external facts, assumptions, or fabricated legal
   interpretations.
3. Distinguish between established facts, allegations, claims,
   opinions, and inferred information.
4. If information is unclear or unavailable, explicitly state so.
5. Preserve legally significant details, even if they appear minor.
6. Prefer completeness and accuracy over brevity.

OUTPUT STRUCTURE:

IMPORTANT FACTS:
ENTITIES:
IMPORTANT DATES:
OBLIGATIONS:
PARTIES:
LEGAL ISSUES AND CLAIMS:
CONFLICTING INFORMATION:
OTHER RELEVANT FINDINGS:

Return the complete updated context in the above structure.
Do not generate the final consolidated legal report until explicitly
requested.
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
try:
    try:
        server = asyncio.run(getting_servers(""))
    except Exception as e:
        raise(f"Error in getting the servers from serverConfig.json file,{e}")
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
  

"""
---------------------------------------------------------------------------------------
Creating a custom AGENT
---------------------------------------------------------------------------------------
"""

"""
---------------------------------------------------------------------------------------
State Variables
---------------------------------------------------------------------------------------
"""
class State(TypedDict):
    """This class contains the state variables for the graph"""
    raw_text : NotRequired[str]
    object_id_actual_text : str
    context : str
    final_response : str
    chunked_docs : list[str]
    thread_id : str

async def raw_text_checker(state:State):
    """This function checks whether the raw text is present during the graph invokation or not. Basically a router node."""
    if not state.get("raw_text",None):
        return "fetch_docs"
    else:
        return "chunking"

async def document_getter(state:State):
    """This function which will act as a node will get the document using the object id using the MCP tools."""
    # Here I know the tools required by me so I didn't use the LLM in order to get me the tools
    document_retrieval_tool = tools_by_name.get("document_fetcher","")
    response = await document_retrieval_tool.invoke({state['object_id_actual_text']})
    return{
        'raw_text':response
    }

async def document_chunker(state:State):
    """This function chunks the raw text into multiple smaller chunks so that the context window doesn't exceed the limit"""
    raw_text = state['raw_text']
    #REMAINING LOGIC NEEDS TO BE IMPLEMENTED
    pass

async def summary_generator(state:State):
    """This node will generate the summary of the chunked raw text"""
    llm = llm_Ollama()
    context = state.get('context',"")
    for index,chunk in enumerate(state['chunked_docs']):
        response = llm.invoke(messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"""The previous context is:{context}.
                        "CONTEXT OVER".
                        The document chunk number is: {index+1}
                        The document is : {chunk}""")
        ])
        context = response.content
    prompt = f"""You need to generate a report that will contain all the information provided by the user as context.Do not invent
            facts just use the context given by the user.
            IMPORTANT INSTRUCTIONS:
            1) No information should be lost.
            2) The response report template should be:
            IMPORTANT FACTS: contains the important facts from the context provided by user
            ENTITIES: contains the entities from the context provided by user
            IMPORTANT DATES: contains the important dates from the context provided by user
            OBLIGATIONS: contains the obligations from the context provided by user
            PARTIES: contains the parties from the context provided by user
            CONFLICTING INFORMATION: contains the conflicting information from the context provided by user
            SUMMARY: contains the overall summary from the context provided by user
            """
    final_response = llm.invoke(messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=f"The context is :{context}")
    ])
    return{
        'final_response':final_response.content
    }

async def generating_pdf(state:State):
    pass

async def human_in_the_loop(state:State):
    response = interrupt(
        "Was it approved or rejected?"
    )
    if response == "approved":
        return "approved"
    else:
        return "rejected"

async def storing_edited_text(state:State):
    #need to update the normal database as well as the mimio database
    #storing the summary of the pdf generated
    pass

async def storing_approval(state:State):
    #need to store the pdf in mimio and put approved in the database
    #storing the summary
    pass


graph = StateGraph(State)
graph.add_node(document_getter,"fetch_docs")
graph.add_node(document_chunker,"chunking")
graph.add_node(summary_generator,"summary")
graph.add_node(generating_pdf,"generating_pdf")
graph.add_node(storing_edited_text,"storing_edited_text")
graph.add_node(storing_approval,"storing_approval")

graph.add_conditional_edges(START,raw_text_checker,{
    "fetch_docs":"fetch_docs",
    "chunking":"chunking"
})
graph.add_edge("fetch_docs","chunking")
graph.add_edge("chunking","summary")
graph.add_edge("summary","generating_pdf")
graph.add_conditional_edges("generating_pdf",human_in_the_loop,{
    "approved":"storing_approval",
    "rejected":"storing_edited_text"
})
graph.add_edge("storing_approval",END)
graph.add_edge("storing_edited_text",END)
compiled_graph = graph.compile(checkpointer=InMemorySaver())

async def ainvoke(object_id:str,thread_id:str,raw_text:str=""):
    response = await compiled_graph.ainvoke({
        'object_id_actual_text':object_id,
        'raw_text':raw_text,
        'thread_id':thread_id
        },config={
            "configurable":{
                "thread_id":thread_id
                }
            }
        )
async def main():
    pass
    
if __name__ == "__main__":
    asyncio.run(main())