import { useState, type FormEvent } from "react";
import { aiService } from "../../services/aiService";
import { extractErrorMessage } from "../../services/apiClient";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import type { AIAssistantResponse } from "../../types/ai";

export function AIAssistant() {
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState<{ question: string; response: AIAssistantResponse }[]>(
    []
  );
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!question.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const response = await aiService.ask(question);
      setHistory((prev) => [...prev, { question, response }]);
      setQuestion("");
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="page">
      <h1>AI Retail Assistant</h1>
      <p className="page-subtitle">
        Ask about any product in the store. Answers are always grounded in real inventory data.
      </p>
      <ErrorBanner message={error} />

      <div className="ai-chat-history">
        {history.map((entry, index) => (
          <div key={index} className="ai-exchange">
            <div className="ai-question">{entry.question}</div>
            <div className={`ai-answer ${entry.response.grounded ? "grounded" : "ungrounded"}`}>
              {entry.response.answer}
            </div>
          </div>
        ))}
      </div>

      <form className="ai-input-form" onSubmit={handleSubmit}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g. Do you have any Coca-Cola?"
        />
        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? "Asking..." : "Ask"}
        </button>
      </form>
    </div>
  );
}
