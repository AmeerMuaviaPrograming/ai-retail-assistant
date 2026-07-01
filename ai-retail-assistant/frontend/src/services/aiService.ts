import { apiClient } from "./apiClient";
import type { AIAssistantResponse } from "../types/ai";

export const aiService = {
  async ask(question: string): Promise<AIAssistantResponse> {
    const { data } = await apiClient.post<AIAssistantResponse>("/ai/ask", { question });
    return data;
  },
};
