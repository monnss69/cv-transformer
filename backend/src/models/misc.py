# All miscellaneous models used in other files
from pydantic import BaseModel
from typing import Optional


class MonthYear(BaseModel):
    year: Optional[int]
    month: Optional[int]
