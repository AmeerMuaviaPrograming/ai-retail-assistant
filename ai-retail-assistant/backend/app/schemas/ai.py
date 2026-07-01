"""Pydantic schemas for the AI Retail Assistant."""

import uuid

from pydantic import BaseModel, Field


class AIAssistantQuery(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class AIAssistantResponse(BaseModel):
    answer: str
    matched_product_ids: list[uuid.UUID]
    grounded: bool
    """
    True if the answer was generated from real database matches.
    False if no matching product was found and the answer is a
    polite "unavailable" message. The frontend can use this to
    style the response differently (e.g., no 'view product' link).
    """
