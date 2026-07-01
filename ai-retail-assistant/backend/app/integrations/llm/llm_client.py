"""
Abstract LLM client interface.

Defines the contract every LLM provider must satisfy. The rest of
the application depends on this interface, not on any concrete
provider — swapping providers (or adding a second one, e.g. for
on-robot local inference later) means writing a new class here,
touching nothing else.
"""

from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """
        Sends a system + user prompt to the LLM and returns the raw
        text response. Implementations must raise LLMProviderError
        on any failure (network, auth, rate limit) rather than
        letting provider-specific exceptions leak upward.
        """
        raise NotImplementedError
