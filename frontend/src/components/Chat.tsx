import { useEffect, useRef, useState, type FormEvent } from "react";
import { api, type DocumentInfo, type Source } from "../api";
import { SourceList } from "./SourceList";

type Message =
  | { role: "user"; text: string }
  | { role: "assistant"; text: string; sources: Source[] }
  | { role: "error"; text: string };

type Props = { document: DocumentInfo };

export const Chat = ({ document }: Props) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [isThinking, setIsThinking] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isThinking]);

  const ask = async (event: FormEvent) => {
    event.preventDefault();
    const text = question.trim();
    if (text.length < 2 || isThinking) return;
    setQuestion("");
    setMessages((m) => [...m, { role: "user", text }]);
    setIsThinking(true);
    try {
      const reply = await api.ask(document.id, text);
      setMessages((m) => [...m, { role: "assistant", text: reply.answer, sources: reply.sources }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "error", text: (e as Error).message }]);
    } finally {
      setIsThinking(false);
    }
  };

  return (
    <section className="chat">
      <header>
        <h2>{document.filename}</h2>
      </header>
      <div className="messages">
        {messages.length === 0 && <p className="placeholder">Ask anything about this document.</p>}
        {messages.map((message, i) => (
          <div key={i} className={`message ${message.role}`}>
            <p>{message.text}</p>
            {message.role === "assistant" && <SourceList sources={message.sources} />}
          </div>
        ))}
        {isThinking && <div className="message assistant typing">Thinking…</div>}
        <div ref={bottomRef} />
      </div>
      <form className="ask" onSubmit={ask}>
        <input
          autoFocus
          placeholder="e.g. What is the vacation policy?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button className="primary" disabled={isThinking}>
          Ask
        </button>
      </form>
    </section>
  );
};
