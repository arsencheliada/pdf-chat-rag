import { useRef, useState, type ChangeEvent } from "react";
import { api, type DocumentInfo } from "../api";

type Props = {
  documents: DocumentInfo[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onUploaded: (document: DocumentInfo) => void;
  onDeleted: () => void;
};

export const DocumentList = ({ documents, activeId, onSelect, onUploaded, onDeleted }: Props) => {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const upload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setError(null);
    setIsUploading(true);
    try {
      onUploaded(await api.upload(file));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setIsUploading(false);
    }
  };

  const remove = async (id: string) => {
    await api.remove(id);
    onDeleted();
  };

  return (
    <aside className="sidebar">
      <h1>Chat with PDF</h1>
      <input ref={inputRef} type="file" accept="application/pdf" hidden onChange={upload} />
      <button className="primary" disabled={isUploading} onClick={() => inputRef.current?.click()}>
        {isUploading ? "Indexing..." : "Upload PDF"}
      </button>
      {error && <p className="error">{error}</p>}
      <ul>
        {documents.map((doc) => (
          <li key={doc.id} className={doc.id === activeId ? "active" : undefined} onClick={() => onSelect(doc.id)}>
            <span className="name">{doc.filename}</span>
            <span className="meta">
              {doc.pages} pages · {doc.chunks} chunks
            </span>
            <button
              className="remove"
              aria-label="Delete document"
              onClick={(e) => {
                e.stopPropagation();
                remove(doc.id);
              }}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
    </aside>
  );
};
