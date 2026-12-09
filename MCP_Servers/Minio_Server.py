
#Will implement this in the mcp tool only
# @tool
#USE THE EXACT TOOL NAME document_fetcher
# async def document_fetcher(data:bytes)->list[str]:
#     """This tool takes raw binary data as an input and returns the chunked documents as output i.e., list of strings
#     Parameters:
#         Input -> data:bytes
#             It takes input a binary data
#         Output -> list[str]
#             It returns a list of string as an output
#     """
    
#     with fitz.open(stream=pdf_bytes,filetype="pdf") as pdf_document:
#         text = [p.get_text() for p in pdf_document]