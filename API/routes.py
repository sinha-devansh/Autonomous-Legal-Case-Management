"""
This contains the endpoints and the url
"""

from fastapi import APIRouter
from API.controllers import (get_document,
                             delete_document,
                             insert_document,
                             update_document)


router = APIRouter()

"""
Endpoint to get the document using the document_id
"""
router.add_api_route(
    path="/document/{document_id}",
    endpoint=get_document,
    methods=["GET"]
)

"""
Endpoint to delete the document using the document_id
"""
router.add_api_route(
    path = "/document/{document_id}",
    endpoint=delete_document,
    methods=["DELETE"],

)

"""
Endpoint to add a document
"""
router.add_api_route(
    path="/document",
    endpoint=insert_document,
    methods=["POST"]
)

"""
Endpoint to update the document
"""
router.add_api_route(
    path="/document/{document_id}",
    endpoint=update_document,
    methods=["PATCH"]
)
