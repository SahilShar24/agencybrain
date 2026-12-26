"use client";
import { useEffect, useState } from "react";
import UploadPanel from "@/components/UploadPanel";
import Chat from "@/components/Chat";
import { getClients } from "@/lib/api";

export default function Home() {
  const [clients, setClients] = useState([]);
  const [selected, setSelected] = useState("");
  const [error, setError] = useState("");

  async function loadClients(selectName) {
    try {
      const list = await getClients();
      setClients(list);
      if (selectName) setSelected(selectName);
      else if (!selected && list.length > 0) setSelected(list[0]);
      setError("");
    } catch (err) {
      setError("Cannot reach the backend. Is uvicorn running?");
    }
  }

  useEffect(() => {
    loadClients();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <main className="min-h-screen bg-gray-50 p-6">
      <div className="mx-auto max-w-6xl">
        <h1 className="text-2xl font-bold text-gray-900">AgencyBrain</h1>
        <p className="mb-6 text-gray-600">
          Ask questions about your client contracts, briefs and proposals.
        </p>

        {error && (
          <div className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>
        )}

        <div className="grid gap-6 md:grid-cols-3">
          <div className="space-y-4 md:col-span-1">
            <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
              <label className="mb-1 block text-sm font-medium text-gray-700">Client</label>
              <select
                className="w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
                value={selected}
                onChange={(e) => setSelected(e.target.value)}
              >
                <option value="">Select a client</option>
                {clients.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <UploadPanel defaultClient={selected} onUploaded={(name) => loadClients(name)} />
          </div>

          <div className="md:col-span-2">
            <Chat clientName={selected} />
          </div>
        </div>
      </div>
    </main>
  );
}