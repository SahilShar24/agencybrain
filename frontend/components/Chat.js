"use client";
import { useState, useRef, useEffect } from "react";
import { askQuestion } from "@/lib/api";
import ReactMarkdown from "react-markdown";

export default function Chat({ clientName }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  // Start a fresh chat when the client changes
  useEffect(() => {
    setMessages([]);
  }, [clientName]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function handleSend() {
    const question = input.trim();
    if (!question || loading) return;

    setMessages((m) => [...m, { role: "user", text: question }]);
    setInput("");
    setLoading(true);

    try {
      const data = await askQuestion(question, clientName);
      setMessages((m) => [
        ...m,
        { role: "assistant", text: data.answer, sources: data.sources },
      ]);
    } catch (err) {
      setMessages((m) => [
        ...m,
        { role: "assistant", text: `Error: ${err.message}`, sources: [] },
      ]);
    } finally {
      setLoading(false);
    }
  }

  if (!clientName) {
    return (
      <div className="flex h-full items-center justify-center rounded-xl border border-dashed border-gray-300 p-8 text-gray-500">
        Select or upload a client to start chatting.
      </div>
    );
  }

  return (
    <div className="flex h-[600px] flex-col rounded-xl border border-gray-200 bg-white shadow-sm">
      <div className="border-b border-gray-200 px-4 py-3 font-semibold text-gray-900">
        Chat: {clientName}
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        {messages.length === 0 && (
          <p className="text-sm text-gray-500">
            Ask something like: &quot;How many revision rounds are included?&quot;
          </p>
        )}

        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "text-right" : "text-left"}>
            <div
              className={`inline-block max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-2 text-sm ${
                m.role === "user"
                  ? "bg-blue-600 text-white"
                  : "bg-gray-100 text-gray-900"
              }`}
            >
                <ReactMarkdown>{m.text}</ReactMarkdown>
            </div>

            {m.sources && m.sources.length > 0 && (
              <details className="mt-2 max-w-[85%] text-left text-xs text-gray-600">
                <summary className="cursor-pointer font-medium">
                  Sources ({m.sources.length})
                </summary>
                <ul className="mt-1 space-y-2">
                  {m.sources.map((s) => (
                    <li key={s.number} className="rounded-lg border border-gray-200 bg-gray-50 p-2">
                      <div className="font-semibold">
                        [{s.number}] {s.title}, page {s.page}
                      </div>
                      <div className="mt-1">{s.text}</div>
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </div>
        ))}

        {loading && <p className="text-sm text-gray-500">Thinking...</p>}
        <div ref={bottomRef} />
      </div>

      <div className="flex gap-2 border-t border-gray-200 p-3">
        <input
          className="flex-1 rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
          placeholder="Ask about this client's documents..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <button
          onClick={handleSend}
          disabled={loading}
          className="rounded-lg bg-blue-600 px-4 py-2 font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          Send
        </button>
      </div>
    </div>
  );
}