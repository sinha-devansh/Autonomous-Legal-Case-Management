"""
This contains the schemas for the input,output, update and delete endpoints
"""
from pydantic import BaseModel,Field
from typing import Optional

class InsertDocumentSchema(BaseModel):

    file_name: str = Field(..., min_length=1)
    file_type: str
    content_type: str
    file_size: int = Field(..., gt=0)

    description: Optional[str] = None
    metadata: Optional[dict] = None


class DeleteDcoumentSchema(BaseModel):
    pass

class UpdateDocumentSchema(BaseModel):
    pass

class ResponseDocumentSchema(BaseModel):
    pass

class FetchDocumentSchema(BaseModel):
    pass