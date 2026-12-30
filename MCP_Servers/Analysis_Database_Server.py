from mcp.server import FastMCP

mcp = FastMCP("Database_Handler",
              host="",
              port=8024,
              streamable_http_path="/database",
              warn_on_duplicate_tools=True)

@mcp.tool(name="database_writing")
async def storing_in_the_analysis_database(
    object_id_raw_text:str,
    object_id_generated_text:str,
    timestamp : str,#Need to know the actual type
    object_id_edited_text:str=None):
    """This tool writes into the database the object id of the raw_text, object id of the final summary of that text and
    the timestamp when the user updated it and whether it was approved it by the user or not.

    Args:
        object_id_raw_text (str): It takes the object id of the raw_text
        object_id_generated_text (str) : It takes the object id of the generated_text
        timestamp : The timestamp of approval
        object_id_edited_text (str) : It takes the object id of the edited_text if the text is edited else None
    """
    
@mcp.tool(name="document_fetcher")
async def getting_document(object_id_raw_text:str):
    """This tool reads the extracted text from the database if that text is present"""
    # This will call the api which will host the postgres server containing the info about all the files

