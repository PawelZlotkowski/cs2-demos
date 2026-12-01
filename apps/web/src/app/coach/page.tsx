"use client";

import { LoadingState } from "@/components/LoadingState";
import { ModelNotice } from "@/components/SystemNotice";
import { PillBubble } from "@/components/PillBubble";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { STEP_LABELS } from "@/components/coach/CoachPanel";
import { CoachText } from "@/components/coach/CoachText";
import { KnowledgeTab } from "@/components/coach/KnowledgeTab";
import { PlanTab } from "@/components/coach/PlanTab";
import { ApiError, api } from "@/lib/api/client";
import { COACH_LANGUAGES, useCoachLanguage } from "@/lib/coach/language";
import { useCoachedPlayer } from "@/lib/coach/players";
import type { CitedFinding, CoachLanguage } from "@/lib/contracts";
import { reducedMotion } from "@/lib/motion";
import { useHashTab } from "@/lib/useHashTab";

const TABS = [
  { id: "ask", label: "Ask" },
  { id: "plan", label: "Plan" },
  { id: "knowledge", label: "Knowledge" },
] as const;
type Tab = (typeof TABS)[number]["id"];
const TAB_IDS = TABS.map((t) => t.id);

// Asked in the coach language; the group labels stay English with the rest of the interface
const SUGGESTIONS: { label: string; qs: Record<"en" | "pl", string[]> }[] = [
  {
    label: "Your matches",
    qs: {
      en: [
        "What mistake do I repeat most across my matches?",
        "Where do I die most often, and what should I do instead?",
        "Show me a round where I traded well.",
      ],
      pl: [
        "Jaki błąd powtarzam najczęściej w swoich meczach?",
        "Gdzie najczęściej ginę i co robić zamiast tego?",
        "Pokaż rundę z dobrym trade'em.",
      ],
    },
  },
  {
    label: "How to play",
    qs: {
      en: [
        "How do I entry on Ancient?",
        "How do I hold B site on Anubis?",
        "How much money do we get after losing the pistol round?",
      ],
      pl: ["Jak wejść na A na Ancient?", "Jak bronić B na Anubisie?", "Ile kasy dostajemy po przegranej pistoletówce?"],
    },
  },
];

type Turn = {
  id: number;
  q: string;
  a: string;
  pending: boolean;
  steps: string[];
  error?: boolean;
  source?: "agent" | "template";
  verified?: boolean;
  /** Every citation is a [K..] knowledge card: a how-to answer */
  cardsOnly?: boolean;
  /** Cited match refs ("M2") to match ids, from the answer event or the history row. */
  matches: Record<string, string>;
  /** Cited findings ("M2:F3") with map and round, for the chip text; absent on older rows */
  cited?: Record<string, CitedFinding>;
  /** Language the answer was asked in; a restored row without one reads in the current coach language */
  lang?: string;
};

const onlyCards = (citations: string[]) => citations.length > 0 && citations.every((c) => c.startsWith("K"));

/** "Anubis, round 7" for a cited finding, with the date and id in the title; undefined reads as "match 2, F3" */
function citeLabel(cited: Turn["cited"], ref: string, fid: string) {
  const c = cited?.[`${ref}:${fid}`];
  if (!c) return undefined;
  const where = c.map ?? `Match ${ref.slice(1)}`;
  return { text: `${where}, round ${c.round}`, title: [where, c.when, `round ${c.round}`, fid].filter(Boolean).join(", ") };
}

/** Coach page: Ask across every analysed match of one player, Plan and Knowledge (doc 29 §2.1, R06, R09, R12). */
export default function CoachPage() {
  const { players, error: loadError, playerId, player, pick, retry } = useCoachedPlayer();
  const [tab, setTab] = useHashTab<Tab>(TAB_IDS, "ask");
  const [admin, setAdmin] = useState(false);
  const [language, setLanguage] = useCoachLanguage();
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  // Read out by the one live node: thinking, ready or the error; never the restored history
  const [status, setStatus] = useState("");
  const nextId = useRef(1);
  const aborts = useRef(new Map<number, AbortController>());
  const inputRef = useRef<HTMLInputElement>(null);
  const lastRef = useRef<HTMLDivElement>(null);
  // The top bar's "Ask the coach" opens /coach#ask: start typing there, but not on a plain visit
  const focusAsk = useRef(false);

  useEffect(() => {
    focusAsk.current = window.location.hash === "#ask";
    api
      .features()
      .then((f) => setAdmin(f.lab))
      .catch(() => setAdmin(false));
    const live = aborts.current;
    return () => live.forEach((c) => c.abort());
  }, []);

  // The field only renders once the players are in
  useEffect(() => {
    if (focusAsk.current && inputRef.current) {
      focusAsk.current = false;
      inputRef.current.focus();
    }
  }, [players, tab]);

  // Earlier answers for this player, above new turns (the evidence version hides stale ones server-side)
  useEffect(() => {
    if (!playerId) return;
    let live = true;
    api
      .askHistoryAcross(playerId)
      .then((rows) => {
        if (!live) return;
        const earlier: Turn[] = rows
          .filter((r) => r.answer)
          // The API returns the rows oldest first, the order the thread shows them in
          .map((r) => ({
            id: nextId.current++,
            q: r.question,
            a: r.answer ?? "",
            pending: false,
            steps: [],
            source: r.source === "agent" || r.source === "template" ? r.source : undefined,
            verified: r.source === "agent",
            cardsOnly: onlyCards(r.citations),
            matches: r.matches ?? {},
            cited: r.citedFindings,
            lang: r.lang ?? undefined,
          }));
        setTurns((ts) => [...earlier, ...ts]);
      })
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [playerId]);

  // The newest turn comes into view when it is added and again when its answer lands
  const last = turns[turns.length - 1];
  useEffect(() => {
    lastRef.current?.scrollIntoView({ block: "start", behavior: reducedMotion() ? "auto" : "smooth" });
  }, [turns.length, last?.pending]);

  // `/` focuses Ask, as in the Studio.
  useEffect(() => {
    if (tab !== "ask") return;
    function onKey(e: KeyboardEvent) {
      const el = e.target as HTMLElement | null;
      if (e.key !== "/" || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
      if (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName))) return;
      e.preventDefault();
      inputRef.current?.focus();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [tab]);

  function pickPlayer(id: string) {
    aborts.current.forEach((c) => c.abort());
    aborts.current.clear();
    pick(id);
    setTurns([]);
    setStatus("");
  }

  const patch = (id: number, f: (x: Turn) => Turn) => setTurns((ts) => ts.map((x) => (x.id === id ? f(x) : x)));

  // The server answers one question per user at a time
  const busy = turns.some((x) => x.pending);
  // With no analysed match yet the coach still answers how to play, from the knowledge cards
  const noPlayers = players?.length === 0;
  const canAsk = !!playerId || noPlayers;

  async function ask(raw: string) {
    const question = raw.trim();
    if (!question || !canAsk || busy) return;
    setDraft("");
    const id = nextId.current++;
    setTurns((ts) => [...ts, { id, q: question, a: "", pending: true, steps: [], matches: {}, lang: language }]);
    setStatus("The coach is thinking");
    const ctl = new AbortController();
    aborts.current.set(id, ctl);
    let answered = false;
    const fail = (msg: string) => {
      patch(id, (x) => ({ ...x, a: msg, pending: false, error: true }));
      setStatus(msg);
    };
    try {
      await api.askAcross(
        playerId,
        { question, language },
        (ev) => {
          if (ev.event === "step") {
            const label = STEP_LABELS[ev.data.tool] ?? `Using ${ev.data.tool}`;
            patch(id, (x) => ({ ...x, steps: [...x.steps, label] }));
          } else if (ev.event === "answer") {
            answered = true;
            patch(id, (x) => ({
              ...x,
              a: ev.data.answer,
              pending: false,
              source: ev.data.source,
              verified: ev.data.verified,
              cardsOnly: onlyCards(ev.data.citations),
              matches: ev.data.matches ?? {},
              cited: ev.data.citedFindings,
            }));
            setStatus("Answer ready");
          } else {
            answered = true;
            fail(ev.data.detail);
          }
        },
        ctl.signal,
      );
      if (!answered) fail("The coach stopped before answering.");
    } catch (e) {
      if (ctl.signal.aborted) return;
      if (e instanceof ApiError && e.status === 429) fail("The coach is finishing the last answer. Try again in a moment.");
      else fail(e instanceof Error ? e.message : "The coach did not answer.");
    } finally {
      aborts.current.delete(id);
    }
  }

  function stop(id: number) {
    aborts.current.get(id)?.abort();
    patch(id, (x) => ({ ...x, a: "Answer stopped.", pending: false, error: true }));
    setStatus("Answer stopped.");
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void ask(draft);
  }

  const lang = language === "pl" ? "pl" : "en";

  return (
    <main className={`main page-coach edge-scroll${tab === "knowledge" ? " wide" : ""}`} id="content">
      <header className="page-h">
        <div>
          <h1>Coach</h1>
          <p className="lede">
            {tab === "knowledge"
              ? "What the coach reads before it answers: map notes and Liquipedia by callout, and general cards on the economy, roles, entry and trading, utility and decisions."
              : tab === "plan"
                ? "What to practise next, from the mistakes that keep coming back across your matches."
                : "Ask about your own matches, or how to play Ancient and Anubis. Answers cite the moment or the knowledge card they come from."}
          </p>
        </div>
        <label className="lang-pick">
          <span className="sr-only">Coach language</span>
          <select value={language} onChange={(e) => setLanguage(e.target.value as CoachLanguage)}>
            {COACH_LANGUAGES.map((l) => (
              <option key={l.id} value={l.id}>
                {l.label}
              </option>
            ))}
          </select>
        </label>
      </header>

      <nav className="subtabs" aria-label="Coach">
        <PillBubble value={tab} />
        {TABS.map((t) => (
          <a
            key={t.id}
            href={`#${t.id}`}
            aria-current={tab === t.id ? "page" : undefined}
            onClick={(e) => {
              e.preventDefault();
              setTab(t.id);
            }}
          >
            {t.label}
          </a>
        ))}
      </nav>

      {tab === "knowledge" ? (
        <KnowledgeTab admin={admin} />
      ) : loadError ? (
        <div className="sheet state-sheet"><p role="alert">Your reviewed players could not be loaded.</p>
          <button className="btn btn-line" onClick={retry}>Try again</button>
        </div>
      ) : players === null ? (
        <LoadingState label="Loading reviewed players…" />
      ) : (
        <>
          <ModelNotice />
          {noPlayers ? null : (
          <div className="coach-who">
            {players.length > 1 ? (
              <label className="who-pick">
                <span>Coaching</span>
                <select value={playerId ?? ""} onChange={(e) => pickPlayer(e.target.value)}>
                  {players.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}
                    </option>
                  ))}
                </select>
              </label>
            ) : (
              <p className="who-one">
                Coaching <b>{player?.name}</b>
              </p>
            )}
            {player ? (
              <p className="who-facts">
                <span className="num">{player.matches}</span> {player.matches === 1 ? "match" : "matches"}
                {player.maps.length ? <> on {player.maps.join(" and ")}</> : null}
              </p>
            ) : null}
          </div>
          )}

          {tab === "plan" ? (
            playerId ? <PlanTab playerId={playerId} language={language} /> : null
          ) : (
          <>
          <p className="sr-only" role="status">{status}</p>
          <section className="page-thread" aria-label="Questions and answers">
            {turns.length ? null : noPlayers ? (
              <p className="thread-empty">
                You can ask how to play Ancient and Anubis now. Add a match to ask about your own play.
              </p>
            ) : (
              <p className="thread-empty">
                Ask about a habit across your matches, or how to play a site, a role or the economy. Habits show
                from the second match on.
              </p>
            )}
            {turns.map((x, i) => (
              <div className="qa" key={x.id} ref={i === turns.length - 1 ? lastRef : undefined}>
                <div className="qq">{x.q}</div>
                <div className={`aa${x.error ? " err" : ""}`} lang={x.pending || x.error ? undefined : (x.lang ?? language)}>
                  {x.pending ? (
                    <span className="thinking">{x.steps.length ? `${x.steps[x.steps.length - 1]}…` : "Thinking…"}</span>
                  ) : x.error ? (
                    <><p>{x.a}</p><button className="btn btn-line" disabled={busy} onClick={() => void ask(x.q)}>Ask again</button></>
                  ) : (
                    <CoachText
                      text={x.a}
                      matchFindingHref={(ref, fid) =>
                        x.matches[ref] ? `/studio/${x.matches[ref]}?f=${encodeURIComponent(fid)}` : undefined
                      }
                      matchFindingLabel={(ref, fid) => citeLabel(x.cited, ref, fid)}
                    />
                  )}
                </div>
                {x.pending && <button type="button" className="btn btn-line" onClick={() => stop(x.id)}>Stop</button>}
                {!x.pending && x.source && <p className="aa-note">
                  {x.source === "template"
                    ? "Written from the finding templates."
                    : x.verified
                      ? x.cardsOnly
                        ? "Model answer, checked against the knowledge cards."
                        : "Model answer, checked against the findings."
                      : "Written by the coach model."}
                </p>}
              </div>
            ))}
          </section>

          <div className="page-ask">
            {/* Only while the thread is empty, so six pills never push answers off the screen */}
            {turns.length
              ? null
              : SUGGESTIONS.filter((g) => !noPlayers || g.label === "How to play").map((g) => (
                  <div key={g.label}>
                    <p className="meta">{g.label}</p>
                    <ul className="qs" aria-label={g.label}>
                      {g.qs[lang].map((q) => (
                        <li key={q}>
                          <button type="button" className="q" disabled={busy || !canAsk} onClick={() => void ask(q)}>
                            {q}
                          </button>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
            <form className="ask-row" onSubmit={onSubmit}>
              <div className="ask-field">
                <label className="sr-only" htmlFor="coach-page-ask">
                  Question for the coach
                </label>
                <input
                  ref={inputRef}
                  className="field"
                  id="coach-page-ask"
                  placeholder={noPlayers ? "Ask how to play Ancient or Anubis" : "Ask about your matches or how to play a map"}
                  autoComplete="off"
                  aria-keyshortcuts="/"
                  value={draft}
                  onChange={(e) => setDraft(e.target.value)}
                />
                <button
                  type="submit"
                  className="ask-send"
                  aria-label="Send question"
                  title="Send question"
                  disabled={!draft.trim() || !canAsk || busy}
                >
                  <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
                    <path d="M8 13V3m-5 5 5-5 5 5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </button>
              </div>
            </form>
          </div>
          </>
          )}
          {noPlayers ? (
            <div className="empty">
              <p>No reviewed matches yet. Add a match and pick a player, and the coach can compare your matches here.</p>
              <Link className="btn btn-fill" href="/upload">
                Add match
              </Link>
            </div>
          ) : null}
        </>
      )}
    </main>
  );
}
