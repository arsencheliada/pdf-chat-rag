export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type DocumentInfo = {
  id: string;
  filename: string;
  pages: number;
  chunks: number;
  uploaded_at: string;
};

export type Source = { index: number; page: number; text: string; score: number };

export type ChatAnswer = { answer: string; sources: Source[]; provider: string };

const parse = async <T>(response: Response): Promise<T> => {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : `Request failed: ${response.status}`);
  }
  return response.status === 204 ? (undefined as T) : response.json();
};

export const api = {
  documents: () => fetch(`${API_URL}/api/documents`).then(parse<DocumentInfo[]>),
  upload: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return fetch(`${API_URL}/api/documents`, { method: "POST", body: form }).then(parse<DocumentInfo>);
  },
  remove: (id: string) => fetch(`${API_URL}/api/documents/${id}`, { method: "DELETE" }).then(parse<void>),
  ask: (documentId: string, question: string) =>
    fetch(`${API_URL}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ document_id: documentId, question }),
    }).then(parse<ChatAnswer>),
};
