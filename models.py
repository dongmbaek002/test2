from dataclasses import dataclass
from typing import Optional

@dataclass
class Article:
    title: str
    url: str
    source: str
    date: Optional[str] = None
    content: Optional[str] = None
    is_relevant: bool = True
