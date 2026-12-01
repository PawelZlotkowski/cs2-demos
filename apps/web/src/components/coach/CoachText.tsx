"use client";

import Link from "next/link";
import { Fragment, useEffect, useReducer, useState, type ReactNode } from "react";
import { api } from "@/lib/api/client";
import type { KnowledgePassage } from "@/lib/contracts";
import { formatClock } from "@/lib/replay/time";
import { passageLinks } from "./KnowledgeTab";

/** [F12], [t:34.5], [m3], [K7], [M2:F3] (a finding in another match, Coach page) and lists such as [F1, F2]. */
const TOK = String.raw`(?:M\d+:F\d+|F\d+|m\d+|K\d+|t:\d+(?:\.\d+)?)`;
const TOKEN_RE = new RegExp(String.raw`\[(${TOK}(?:\s*,\s*${TOK})*)\]`, "g");

export type CiteHandlers = {
  onHighlightFinding?: (id: string | null) => void;
  onFinding?: (id: string) => void;
  onSeek?: (t: number) => void;
  onMoment?: (id: string) => void;
  /** Label for a finding token, e.g. "Untraded death"; the id stays in the chip's title. */
  findingLabel?: (id: string) => string | undefined;
  /** Label for a moment token, e.g. "moment 3, untraded death". */
  momentLabel?: (id: string) => string | undefined;
  /** Link for a finding in another match ("M2", "F3"); without it the token is plain text. */
  matchFindingHref?: (ref: string, findingId: string) => string | undefined;
  /** Chip text and title for that finding, e.g. "Anubis, round 7"; without it the chip reads "match 2, F3". */
  matchFindingLabel?: (ref: string, findingId: string) => { text: string; title: string } | undefined;
};

type Props = CiteHandlers & {
  text: string;
  className?: string;
  /** False where the knowledge API is out of reach (a shared link): passage tokens are left out. */
  passages?: boolean;
};

/** A citation the model left unfinished, such as "[K...]" or "[F…]": nothing to open, so not shown. */
const STUB_RE = /\s*\[[A-Za-z]{0,2}\d*:?\s*(?:\.{2,}|…)\]/g;

/** Knowledge cards by id for the whole page, fetched once each; null when the lookup failed. */
const cards = new Map<string, KnowledgePassage | null>();
const loads = new Map<string, Promise<unknown>>();

function loadCard(id: string): Promise<unknown> {
  if (!loads.has(id)) loads.set(id, api.getKnowledge(id).then((p) => cards.set(id, p), () => cards.set(id, null)));
  return loads.get(id)!;
}

function passageIds(text: string): string[] {
  return [...text.matchAll(TOKEN_RE)].flatMap((m) => m[1].split(/\s*,\s*/)).filter((t) => t.startsWith("K"));
}

/** Coach prose with seekable citation tokens and knowledge passages that open under the line citing them. */
export function CoachText({ text: raw, className, passages = true, ...h }: Props) {
  const text = raw.replace(STUB_RE, "");
  // The open card and the line (text between newlines) whose chip opened it
  const [open, setOpen] = useState<{ id: string; line: number } | null>(null);
  const [, redraw] = useReducer((n: number) => n + 1, 0);

  // Chip titles: look up each cited card once, unless the knowledge API is out of reach
  useEffect(() => {
    if (!passages) return;
    let live = true;
    for (const id of passageIds(text)) if (!cards.has(id)) void loadCard(id).then(() => live && redraw());
    return () => {
      live = false;
    };
  }, [text, passages]);

  function showPassage(id: string, line: number) {
    if (open?.id === id && open.line === line) {
      setOpen(null);
      return;
    }
    // A lookup that failed is tried again when its card is opened
    if (cards.get(id) === null) {
      cards.delete(id);
      loads.delete(id);
    }
    setOpen({ id, line });
    void loadCard(id).then(redraw);
  }

  function token(tok: string, key: string, line: number): ReactNode {
    if (tok.startsWith("t:")) {
      const t = Number(tok.slice(2));
      return h.onSeek ? (
        <button key={key} type="button" className="cite" title="Seek to this time" onClick={() => h.onSeek!(t)}>
          {formatClock(t)}
        </button>
      ) : (
        <span key={key} className="cite">
          {formatClock(t)}
        </span>
      );
    }
    if (tok.startsWith("M")) {
      const [ref, fid] = tok.split(":");
      const href = h.matchFindingHref?.(ref, fid);
      const named = h.matchFindingLabel?.(ref, fid);
      const label = named?.text ?? `match ${ref.slice(1)}, ${fid}`;
      return href ? (
        <Link key={key} className="cite" href={href} title={`Open this finding in the Studio${named ? `: ${named.title}` : ""}`}>
          {label}
        </Link>
      ) : (
        <span key={key} className="cite" title={named?.title}>
          {label}
        </span>
      );
    }
    if (tok.startsWith("F") && h.onFinding) {
      return (
        <button key={key} type="button" className="cite" title={`Jump to ${tok}`}
          onFocus={() => h.onHighlightFinding?.(tok)} onBlur={() => h.onHighlightFinding?.(null)}
          onMouseEnter={() => h.onHighlightFinding?.(tok)} onMouseLeave={() => h.onHighlightFinding?.(null)}
          onClick={() => h.onFinding!(tok)}>
          {h.findingLabel?.(tok) ?? tok}
        </button>
      );
    }
    if (tok.startsWith("m") && h.onMoment) {
      return (
        <button key={key} type="button" className="cite" title="Open this moment" onClick={() => h.onMoment!(tok)}>
          {h.momentLabel?.(tok) ?? tok}
        </button>
      );
    }
    if (tok.startsWith("K")) {
      if (!passages) return null;
      const isOpen = open?.id === tok && open.line === line;
      return (
        <button
          key={key}
          type="button"
          className="cite"
          aria-expanded={isOpen}
          title={`Show the source passage (${tok})`}
          onClick={() => showPassage(tok, line)}
        >
          {isOpen && !cards.has(tok) ? "…" : cards.get(tok)?.title ?? tok}
        </button>
      );
    }
    return (
      <span key={key} className="cite" title={tok.startsWith("F") ? tok : undefined}>
        {tok.startsWith("m") ? h.momentLabel?.(tok) ?? tok : tok.startsWith("F") ? h.findingLabel?.(tok) ?? tok : tok}
      </span>
    );
  }

  const parts: ReactNode[] = [];
  let n = 0;
  const lines = text.split("\n");
  lines.forEach((line, li) => {
    let last = 0;
    for (const m of line.matchAll(TOKEN_RE)) {
      const at = m.index ?? 0;
      if (at > last) parts.push(<Fragment key={`s${n++}`}>{line.slice(last, at)}</Fragment>);
      m[1].split(/\s*,\s*/).forEach((tok, i) => {
        if (i) parts.push(<Fragment key={`c${n++}`}> </Fragment>);
        parts.push(token(tok, `t${n++}`, li));
      });
      last = at + m[0].length;
    }
    if (last < line.length) parts.push(<Fragment key={`s${n++}`}>{line.slice(last)}</Fragment>);
    const card =
      open?.line === li && cards.has(open.id)
        ? cards.get(open.id) ?? { id: open.id, title: "Passage not found", map: "", source: "", text: "" }
        : null;
    // The card is a block, so it stands in for this line's newline
    if (card)
      parts.push(
        <span key={`k${n++}`} className="k-passage" role="note">
          <b>{card.title}</b>
          {card.text ? <span className="k-text">{passageLinks(card.text)}</span> : null}
          {card.source ? <span className="k-src">Source: {card.source}</span> : null}
          <button type="button" className="link k-close" onClick={() => setOpen(null)}>
            Close
          </button>
        </span>,
      );
    else if (li < lines.length - 1) parts.push(<Fragment key={`n${n++}`}>{"\n"}</Fragment>);
  });

  return <span className={className}>{parts}</span>;
}
