from pydantic import BaseModel, Field
from typing import Literal, Optional


Level = Literal["honest", "balanced", "bold"]


class TailorRequest(BaseModel):
    resume_text: str = Field(..., description="Plain text resume content")
    jd_text: str = Field(..., description="Job description text")
    level: Level = Field("balanced", description="honest | balanced | bold")
    company: Optional[str] = Field(None, description="Optional company name")
    role: Optional[str] = Field(None, description="Optional target role title")


class TailorResponse(BaseModel):
    tailored_resume_text: str
    notes: str
