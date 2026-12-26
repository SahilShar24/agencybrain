"use client";
import { useState, useEffect } from "react";
import { checkScope } from "@/lib/api";

const VERDICTS = {
  in_scope: { label: "In scope", style: "bg-green-100 text-green-800 border-green-300" },
  out_of_scope: { label: "Out of scope", style: "bg-red-100 text-red-800 border-red-300" },
  unclear: { label: "Unclear", style: "bg-yellow-100 text-yellow-800 border-yellow-300" },
};

export default function ScopeCheck({ clientName }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setResult(null);
    setError("");
  }, [clientName]);

  async function handleCheck() {
    if (!text.trim() || loading) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await checkScope(text.trim(), clientName));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function copyReply() {
    try {
      await navigator.clipboard.writeText(result.suggested_reply);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      setError("Could not copy. Select the text and copy it manually.");
    }
  }

  if (!clientName) {
    return (
      <div className="flex h-full items-center justify-center rounded-xl border border-dashed border-gray-300 p-8 text-gray-500">
        Select or upload a client to check a request.
      </div>
    );
  }

  const verdict = result ? VERDICTS[result.verdict] : null;

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
      <h2 className="mb-1 text-lg font-semibold text-gray-900">
        Scope check: {clientName}
      </h2>
      <p className="mb-3 text-sm text-gray-600">
        Paste a client request to see whether the contract covers it.
      </p>

      <textarea
        className="mb-3 h-28 w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
        placeholder='e.g. "Can you add a Hindi version of the website?"'
        value={text}
        onChange={(e) => setText(e.target.value)}
      />

      <button
        onClick={handleCheck}
        disabled={loading}
        className="rounded-lg bg-blue-600 px-4 py-2 font-medium text-white hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? "Checking the contract..." : "Check scope"}
      </button>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      {result && (
        <div className="mt-5 space-y-4">
          <span
            className={`inline-block rounded-full border px-3 py-1 text-sm font-semibold ${verdict.style}`}
          >
            {verdict.label}
          </span>

          <p className="text-sm text-gray-900">{result.reason}</p>

          {result.clauses.length > 0 && (
            <div>
              <h3 className="mb-2 text-sm font-semibold text-gray-700">Contract clauses</h3>
              <ul className="space-y-2">
                {result.clauses.map((c, i) => (
                  <li key={i} className="rounded-lg border border-gray-200 bg-gray-50 p-3 text-sm">
                    <p className="text-gray-900">&ldquo;{c.quote}&rdquo;</p>
                    <p className="mt-1 text-xs text-gray-500">
                      {c.title ? `${c.title}, page ${c.page}` : `Source ${c.source_number}`}
                      {" · "}
                      {c.verified ? (
                        <span className="text-green-700">Verified in document</span>
                      ) : (
                        <span className="text-orange-600">Not found word for word, check manually</span>
                      )}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.suggested_reply && (
            <div>
              <div className="mb-2 flex items-center justify-between">
                <h3 className="text-sm font-semibold text-gray-700">Suggested reply</h3>
                <button
                  onClick={copyReply}
                  className="rounded-lg border border-gray-300 px-3 py-1 text-xs font-medium text-gray-700 hover:bg-gray-100"
                >
                  {copied ? "Copied" : "Copy"}
                </button>
              </div>
              <div className="whitespace-pre-wrap rounded-lg border border-gray-200 bg-white p-3 text-sm text-gray-900">
                {result.suggested_reply}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}