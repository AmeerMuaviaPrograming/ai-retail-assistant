"""
Business logic for the AI Retail Assistant.

STRICT RULE: this service never asks the LLM to supply facts. The
flow is always:
    1. Extract intent/keywords from the user's question (simple,
       deterministic — not LLM-based, so step 2 can't be skipped).
    2. Query the database via SearchService for matching products.
    3. If nothing matches, return a fixed, non-LLM "unavailable"
       message — the LLM is never invoked with zero grounding data,
       so it has no opportunity to invent a product that doesn't exist.
    4. If matches exist, hand the LLM ONLY the real DB data (as JSON)
       and ask it to phrase a natural-language answer. The prompt
       explicitly forbids adding any information not present in
       that data.
"""

from sqlalchemy.orm import Session

from app.integrations.llm.llm_client import LLMClient
from app.schemas.ai import AIAssistantResponse
from app.schemas.search import ProductSearchParams
from app.services.search_service import SearchService

_SYSTEM_PROMPT = (
    "You are a retail store assistant. You will be given a customer question "
    "and a JSON list of matching products retrieved from the store's live "
    "database. Using ONLY the information in that JSON, write a short, "
    "friendly, natural-language answer to the customer's question. "
    "Do not mention prices, quantities, or details that are not present in "
    "the JSON. Do not invent or assume anything about products, stock, or "
    "pricing beyond what is given. If the JSON is empty, say the item is "
    "not currently available in the store. Keep the answer under 4 sentences."
)

_NO_RESULTS_MESSAGE = (
    "I'm sorry, I couldn't find that product in our store right now. "
    "It may not be carried here, or it could be listed under a different name — "
    "feel free to ask a staff member for help."
)


class AIService:
    def __init__(self, db: Session, llm_client: LLMClient) -> None:
        self.search_service = SearchService(db)
        self.llm_client = llm_client

    def ask(self, question: str) -> AIAssistantResponse:
        search_params = ProductSearchParams(query=question.strip(), limit=5)
        results, total = self.search_service.search_products(search_params)

        if total == 0:
            return AIAssistantResponse(
                answer=_NO_RESULTS_MESSAGE,
                matched_product_ids=[],
                grounded=False,
            )

        product_facts = [
            {
                "name": product.name,
                "brand_id": str(product.brand_id),
                "category_id": str(product.category_id),
                "price": str(product.price),
                "available_quantity": product.available_quantity,
                "description": product.description,
            }
            for product in results
        ]

        user_prompt = (
            f"Customer question: {question}\n\n"
            f"Matching products (from live database, JSON):\n{product_facts}"
        )

        answer = self.llm_client.generate(
            system_prompt=_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        return AIAssistantResponse(
            answer=answer,
            matched_product_ids=[product.id for product in results],
            grounded=True,
        )
