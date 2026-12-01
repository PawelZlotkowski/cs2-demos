"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { LoadingState } from "@/components/LoadingState";
import { api } from "@/lib/api/client";
import type { CitedFinding, MyAskItem } from "@/lib/contracts";
import { errorText } from "@/lib/format";
import { CoachText } from "./CoachText";

/** "Anubis, round 7" for a cited finding, with the date and id in the title; undefined reads as "match 2, F3" */
export function citeLabel(cited: Record<string, CitedFinding> | undefined, ref: string, fid: string) {
  const c = cited?.[`${ref}:${fid}`];
  if (!c) return undefined;
  const where = c.map ?? `Match ${ref.slice(1)}`;
  return { text: `${where}, round ${c.round}`, title: [where, c.when, `round ${c.round}`, fid].filter(Boolean).join(", ") };
}

function dayLabel(d: Date): string {
  const today = new Date();
  const yesterday = new Date(today.getFullYear(), today.getMonth(), today.getDate() - 1);
  if (d.toDateString() === today.toDateString()) return "Today";
  if (d.toDateString() === yesterday.toDateString()) return "Yesterday";
  return d.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: d.getFullYear() === today.getFullYear() ? undefined : "numeric",
  });
}

// shortcut: a length guess decides whether the answer gets a "Show all" control; measure the clamp if it misjudges
const isLong = (text: string) => text.length > 320 || text.split("\n").length > 4;

/** Coach page, History: every question this user has asked, on the Coach page or inside a match. */
export function HistoryTab() {
  const [rows, setRows] = useState<MyAskItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [open, setOpen] = useState<Set<number>>(new Set());

  useEffect(() => {
    let live = true;
    setRows(null);
    setError(null);
    api
      .myAsks()
      .then((r) => live && setRows(r))
      .catch((e: unknown) => live && setError(errorText(e, "Your questions could not be loaded.")));
    return () => {
      live = false;
    };
  }, [attempt]);

  if (error)
    return (
      <div className="sheet state-sheet">
        <p role="alert">{error}</p>
        <button type="button" className="btn btn-line" onClick={() => setAttempt((n) => n + 1)}>
          Try again
        </button>
      </div>
    );
  if (!rows) return <LoadingState label="Loading your questions…" />;
  if (!rows.length)
    return (
      <section className="page-thread">
        <p className="thread-empty">No questions yet. Ask one in the Ask tab.</p>
      </section>
    );

  // Newest first from the API, so days come out newest first too
  const days: { label: string; rows: MyAskItem[] }[] = [];
  for (const r of rows) {
    const label = dayLabel(new Date(r.createdAt));
    if (days[days.length - 1]?.label !== label) days.push({ label, rows: [] });
    days[days.length - 1].rows.push(r);
  }

  const toggle = (id: number) =>
    setOpen((s) => {
      const next = new Set(s);
      if (!next.delete(id)) next.add(id);
      return next;
    });

  return (
    <section className="page-thread history" aria-label="Earlier questions">
      {days.map((d) => (
        <div key={d.label}>
          <h2 className="history-day">{d.label}</h2>
          {d.rows.map((r) => {
            const where = r.matchId
              ? [r.map ?? "A match", r.round != null ? `round ${r.round}` : null].filter(Boolean).join(", ")
              : "Coach page";
            const long = !!r.answer && isLong(r.answer);
            const shown = open.has(r.id);
            return (
              <div className="qa" key={r.id}>
                <p className="qr">
                  <time dateTime={r.createdAt}>
                    {new Date(r.createdAt).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}
                  </time>
                  {", "}
                  {r.matchId && r.matchExists ? <Link className="link" href={`/studio/${r.matchId}`}>{where}</Link> : where}
                </p>
                <div className="qq">{r.question}</div>
                <div className={`aa${long && !shown ? " history-clamp" : ""}`} id={`history-a-${r.id}`} lang={r.lang ?? undefined}>
                  {!r.answer ? (
                    "No answer was saved."
                  ) : r.current ? (
                    <CoachText
                      text={r.answer}
                      matchFindingHref={(ref, fid) =>
                        r.matches?.[ref] ? `/studio/${r.matches[ref]}?f=${encodeURIComponent(fid)}` : undefined
                      }
                      matchFindingLabel={(ref, fid) => citeLabel(r.citedFindings, ref, fid)}
                    />
                  ) : (
                    // Read-only: the citations stay as written, nothing to open
                    r.answer
                  )}
                </div>
                {long ? (
                  <button type="button" className="link" aria-expanded={shown} aria-controls={`history-a-${r.id}`} onClick={() => toggle(r.id)}>
                    {shown ? "Show less" : "Show all"}
                  </button>
                ) : null}
                {r.current ? null : <p className="aa-note">From an earlier analysis. Its citations may no longer match.</p>}
              </div>
            );
          })}
        </div>
      ))}
    </section>
  );
}
