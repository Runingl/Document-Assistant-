from pydantic import BaseModel, Field
from typing import List

class KeyInfo(BaseModel):
    """结构化关键信息"""
    title: str = Field(description="文档标题")
    summary: str = Field(description="简短摘要")
    key_points: List[str] = Field(description="3-5 个关键点")
    contacts: List[str] = Field(description="联系人/相关方")
