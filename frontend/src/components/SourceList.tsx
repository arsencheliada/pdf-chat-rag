import { useState } from "react";
import type { Source } from "../api";

type Props = { sources: Source[] };

export const SourceList = ({ sources }: Props) => {
  const [openIndex, setOpenIndex] = useState<number | null>(null);
  if (sources.length === 0) return null;

  return (
    <div className="sources">
      {sources.map((source) => (
        <button
          key={source.index}
          className={`source ${openIndex === source.index ? "open" : ""}`}
          onClick={() => setOpenIndex(openIndex === source.index ? null : source.index)}
        >
          [{source.index}] page {source.page}
        </button>
      ))}
      {openIndex !== null && (
        <blockquote>{sources.find((s) => s.index === openIndex)?.text}</blockquote>
      )}
    </div>
  );
};
