"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";
import type { CitedFinding, MyAskItem } from "@/lib/contracts";
import { CoachText } from "./CoachText";

/** "Anubis, round 7" for a cited finding, with the date and id in the title; undefined reads as "match 2, F3" */
export function citeLabel(cited: Record<string, CitedFinding> | undefined, ref: string, fid: string) {
  const c = cited?.[`${ref}:${fid}`];
  if (!c) return undefined;
  const where = c.map ?? `Match ${ref.slice(1)}`;
  return { text: `${where}, round ${c.round}`, title: [where, c.when, `round ${c.round}`, fid].filter(Boolean).join(", ") };
}

/** The sidebar's buckets, as in ChatGPT and Claude: Today, Yesterday, Previous 7 days, Previous 30 days, then months. */
export function bucketLabel(d: Date, now = new Date()): string {
  const day = (x: Date) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  // round: a day across a clock change is 23 or 25 hours
  const days = Math.round((day(now) - day(d)) / 864e5);
  if (days <= 0) return "Today";
  if (days === 1) return "Yesterday";
  if (days < 7) return "Previous 7 days";
  if (days < 30) return "Previous 30 days";
  return d.toLocaleDateString("en-GB", { month: "long", year: d.getFullYear() === now.getFullYear() ? undefined : "numeric" });
}

// Question-length bars, so the skeleton reads as a list of titles
const SKELETON_WIDTHS = ["72%", "88%", "64%", "80%", "56%", "76%", "68%"];

const where = (r: MyAskItem) =>
  r.matchId ? [r.map ?? "A match", r.round != null ? `round ${r.round}` : null].filter(Boolean).join(", ") : "Coach page";

/** Every question this user has asked, here or inside a match, newest first in day buckets. */
export function ChatList({
  rows,
  error,
  openId,
  onOpen,
  onRetry,
}: {
  rows: MyAskItem[] | null;
  error: boolean;
  openId: number | null;
  onOpen: (id: number) => void;
  onRetry: () => void;
}) {
  // Rows seen on an earlier render; one that arrives later (a new answer) drops in at the top
  const seen = useRef<Set<number> | null>(null);
  const fresh = (id: number) => seen.current !== null && !seen.current.has(id);
  useEffect(() => {
    if (rows) seen.current = new Set(rows.map((r) => r.id));
  }, [rows]);

  if (error)
    return (
      <div className="side-note">
        <p role="alert">Your questions could not be loaded.</p>
        <button type="button" className="link" onClick={onRetry}>
          Try again
        </button>
      </div>
    );
  if (!rows)
    return (
      <div role="status">
        <span className="sr-only">Loading your questions…</span>
        <ul className="side-skel" aria-hidden="true">
          {SKELETON_WIDTHS.map((w, i) => (
            <li key={i} style={{ width: w }} />
          ))}
        </ul>
      </div>
    );
  if (!rows.length) return <p className="side-note">Questions you ask, here or in a match, are kept here.</p>;

  // Newest first from the API, so the buckets come out newest first too
  const groups: { label: string; rows: MyAskItem[] }[] = [];
  const now = new Date();
  for (const r of rows) {
    const label = bucketLabel(new Date(r.createdAt), now);
    if (groups[groups.length - 1]?.label !== label) groups.push({ label, rows: [] });
    groups[groups.length - 1].rows.push(r);
  }

  return (
    <>
      {groups.map((g) => (
        <div className="side-group" key={g.label}>
          <h3>{g.label}</h3>
          <ul>
            {g.rows.map((r) => (
              <li key={r.id}>
                <button
                  type="button"
                  className={fresh(r.id) ? "side-item is-new" : "side-item"}
                  aria-current={r.id === openId ? "true" : undefined}
                  title={r.matchId ? `${r.question} (${where(r)})` : r.question}
                  onClick={() => onOpen(r.id)}
                >
                  {r.question}
                </button>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </>
  );
}

/** One saved question opened from the sidebar, with its answer in full. */
export function SavedAnswer({ row: r }: { row: MyAskItem }) {
  const asked = new Date(r.createdAt);
  return (
    <div className="qa">
      <p className="qr">
        <time dateTime={r.createdAt}>
          {asked.toLocaleDateString("en-GB", { day: "numeric", month: "short" })},{" "}
          {asked.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}
        </time>
        {", "}
        {r.matchId && r.matchExists ? <Link className="link" href={`/studio/${r.matchId}`}>{where(r)}</Link> : where(r)}
      </p>
      <div className="qq">{r.question}</div>
      <div className="aa" lang={r.lang ?? undefined}>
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
      {r.current ? null : <p className="aa-note">From an earlier analysis. Its citations may no longer match.</p>}
    </div>
  );
}
