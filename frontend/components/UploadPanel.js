"use client";
import { useState } from "react";
import { uploadDocument } from "@/lib/api";

export default function UploadPanel({ defaultClient, onUploaded }) {
  const [file, setFile] = useState(null);
  const [clientName, setClientName] = useState(defaultClient || "");
  const [docType, setDocType] = useState("contract");
  const [status, setStatus] = useState({ type: "", message: "" });
  const [loading, setLoading] = useState(false);

  async function handleSubmit() {
    if (!file || !clientName.trim()) {
      setStatus({ type: "error", message: "Choose a file and enter a client name." });
      return;
    }
    setLoading(true);
    setStatus({ type: "", message: "" });
    try {
      const result = await uploadDocument(file, clientName.trim(), docType);
      setStatus({
        type: "success",
        message: `Uploaded ${result.filename} (${result.total_chunks} chunks indexed).`,
      });
      setFile(null);
      onUploaded(clientName.trim());
    } catch (err) {
      setStatus({ type: "error", message: err.message });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
      <h2 className="mb-3 text-lg font-semibold text-gray-900">Upload a document</h2>

      <label className="mb-1 block text-sm font-medium text-gray-700">Client name</label>
      <input
        className="mb-3 w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
        value={clientName}
        onChange={(e) => setClientName(e.target.value)}
        placeholder="e.g. GreenLeaf Organics"
      />

      <label className="mb-1 block text-sm font-medium text-gray-700">Document type</label>
      <select
        className="mb-3 w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
        value={docType}
        onChange={(e) => setDocType(e.target.value)}
      >
        <option value="contract">Contract / SOW</option>
        <option value="brief">Client brief</option>
        <option value="proposal">Proposal</option>
        <option value="meeting_notes">Meeting notes</option>
        <option value="other">Other</option>
      </select>

      <label className="mb-1 block text-sm font-medium text-gray-700">File (PDF or DOCX)</label>
      <input
        type="file"
        accept=".pdf,.docx"
        className="mb-4 w-full text-sm text-gray-700"
        onChange={(e) => setFile(e.target.files[0] || null)}
      />

      <button
        onClick={handleSubmit}
        disabled={loading}
        className="w-full rounded-lg bg-blue-600 px-4 py-2 font-medium text-white hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? "Uploading and indexing..." : "Upload"}
      </button>

      {status.message && (
        <p
          className={`mt-3 text-sm ${
            status.type === "error" ? "text-red-600" : "text-green-700"
          }`}
        >
          {status.message}
        </p>
      )}
    </div>
  );
}