from pydantic import BaseModel, Field

class FormulaRequest(BaseModel):
    formula: str = Field(min_length=1, max_length=40)
