import { useEffect, useState } from "react";
import { api, type DocumentInfo } from "./api";
import { Chat } from "./components/Chat";
import { DocumentList } from "./components/DocumentList";

export const App = () => {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);

  const refresh = async (selectId?: string) => {
    const list = await api.documents();
    setDocuments(list);
    if (selectId) setActiveId(selectId);
    else if (!list.some((d) => d.id === activeId)) setActiveId(list[0]?.id ?? null);
  };

  useEffect(() => {
    refresh();
  }, []);

  const active = documents.find((d) => d.id === activeId) ?? null;

  return (
    <div className="layout">
      <DocumentList
        documents={documents}
        activeId={activeId}
        onSelect={setActiveId}
        onUploaded={(doc) => refresh(doc.id)}
        onDeleted={() => refresh()}
      />
      <main className="main">
        {active ? (
          <Chat key={active.id} document={active} />
        ) : (
          <div className="placeholder">Upload a PDF to start asking questions about it.</div>
        )}
      </main>
    </div>
  );
};
