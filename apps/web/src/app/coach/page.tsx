"use client";

import { Icon } from "@/components/Icon";
import { LoadingState } from "@/components/LoadingState";
import { ModelNotice } from "@/components/SystemNotice";

import Link from "next/link";
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type FormEvent } from "react";
import { STEP_LABELS } from "@/components/coach/CoachPanel";
import { ChatList, SavedAnswer, citeLabel } from "@/components/coach/ChatHistory";
import { CoachText } from "@/components/coach/CoachText";
import { KnowledgeTab } from "@/components/coach/KnowledgeTab";
import { PlanTab } from "@/components/coach/PlanTab";
import { ApiError, api } from "@/lib/api/client";
import { COACH_LANGUAGES, useCoachLanguage } from "@/lib/coach/language";
import { useCoachedPlayer } from "@/lib/coach/players";
import type { CitedFinding, CoachLanguage, MyAskItem } from "@/lib/contracts";
import { SPRING, flipFrom, reducedMotion } from "@/lib/motion";
import { useHashTab } from "@/lib/useHashTab";

// Ask is the conversation; Plan and Knowledge sit in the sidebar above the history, as in ChatGPT and Claude
const TAB_IDS = ["ask", "plan", "knowledge"] as const;
type Tab = (typeof TAB_IDS)[number];
const SIDE_LINKS = [
  { id: "plan", label: "Practice plan", icon: "target" },
  { id: "knowledge", label: "Knowledge", icon: "book" },
] as const;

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
  const scrollRef = useRef<HTMLDivElement>(null);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const newRef = useRef<HTMLButtonElement>(null);
  const askRef = useRef<HTMLDivElement>(null);
  const askWas = useRef<{ empty: boolean; rect: DOMRect } | null>(null);
  // The top bar's "Ask the coach" opens /coach#ask: start typing there, but not on a plain visit
  const focusAsk = useRef(false);
  // The sidebar: every saved question, one opened at a time; a drawer on narrow screens
  const [saved, setSaved] = useState<MyAskItem[] | null>(null);
  const [savedError, setSavedError] = useState(false);
  const [openId, setOpenId] = useState<number | null>(null);
  const [sideOpen, setSideOpen] = useState(false);

  const loadSaved = useCallback(() => {
    api
      .myAsks()
      .then((rows) => {
        setSaved(rows);
        setSavedError(false);
      })
      .catch(() => setSavedError(true));
  }, []);
  useEffect(loadSaved, [loadSaved]);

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

  // The drawer takes focus when it opens; Escape hands it back to the toggle
  useEffect(() => {
    if (!sideOpen) return;
    newRef.current?.focus();
    function onKey(e: KeyboardEvent) {
      if (e.key !== "Escape") return;
      setSideOpen(false);
      toggleRef.current?.focus();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [sideOpen]);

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
    // Each question stands on its own (the model sees no earlier turn), so one asked under a saved answer joins this visit's thread
    setOpenId(null);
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
            // The saved row appears under Today
            loadSaved();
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

  function openSaved(id: number) {
    setTab("ask");
    setOpenId(id);
    setSideOpen(false);
    scrollRef.current?.scrollTo({ top: 0 });
  }

  // An answer still being written is kept server-side and shows up under Today when it lands
  function newQuestion() {
    setTab("ask");
    setOpenId(null);
    setTurns([]);
    setStatus("");
    setSideOpen(false);
    if (inputRef.current) inputRef.current.focus();
    else focusAsk.current = true;
  }

  const lang = language === "pl" ? "pl" : "en";
  const opened = openId == null ? undefined : saved?.find((r) => r.id === openId);
  const empty = !opened && !turns.length;

  // The composer glides between the middle (empty) and the bottom (a thread), as in ChatGPT, instead of jumping
  useLayoutEffect(() => {
    const el = askRef.current;
    if (!el) {
      askWas.current = null;
      return;
    }
    const rect = el.getBoundingClientRect();
    const was = askWas.current;
    if (was && was.empty !== empty) flipFrom(el, was.rect, { scale: false, duration: 520, easing: SPRING });
    askWas.current = { empty, rect };
  });

  return (
    <main className="main page-coach" id="content">
      <aside className={`coach-side glass${sideOpen ? " open" : ""}`} id="coach-side" aria-label="Coach">
        <button type="button" className="side-close" aria-label="Close history" onClick={() => setSideOpen(false)}>
          <Icon name="close" />
        </button>
        <button ref={newRef} type="button" className="side-row side-new" onClick={newQuestion}>
          <Icon name="compose" />
          New question
        </button>
        <nav className="side-nav" aria-label="Coach sections">
          {SIDE_LINKS.map((l) => (
            <a
              key={l.id}
              className="side-row"
              href={`#${l.id}`}
              aria-current={tab === l.id ? "page" : undefined}
              onClick={(e) => {
                e.preventDefault();
                setTab(l.id);
                setSideOpen(false);
              }}
            >
              <Icon name={l.icon} />
              {l.label}
            </a>
          ))}
        </nav>
        <section className="side-recent" aria-labelledby="side-recent-h">
          <h2 id="side-recent-h">Recent</h2>
          <ChatList
            rows={saved}
            error={savedError}
            openId={tab === "ask" ? openId : null}
            onOpen={openSaved}
            onRetry={loadSaved}
          />
        </section>
      </aside>
      {sideOpen ? <div className="side-scrim" aria-hidden="true" onClick={() => setSideOpen(false)} /> : null}

      <div className={`coach-main${tab === "knowledge" ? " wide" : ""}`} ref={scrollRef}>
        <header className="coach-bar">
          <button
            ref={toggleRef}
            type="button"
            className="side-toggle"
            aria-controls="coach-side"
            aria-expanded={sideOpen}
            aria-label="Show history"
            onClick={() => setSideOpen(true)}
          >
            <Icon name="sidebar" />
          </button>
          <h1>{tab === "plan" ? "Practice plan" : tab === "knowledge" ? "Knowledge" : "Coach"}</h1>
          {tab !== "knowledge" && players?.length ? (
            players.length > 1 ? (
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
            )
          ) : null}
          {tab !== "knowledge" && player ? (
            <p className="who-facts">
              <span className="num">{player.matches}</span> {player.matches === 1 ? "match" : "matches"}
              {player.maps.length ? <> on {player.maps.join(" and ")}</> : null}
            </p>
          ) : null}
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

        {tab === "knowledge" ? (
          <>
            <p className="lede">
              What the coach reads before it answers: map notes and Liquipedia by callout, and general cards on the
              economy, roles, entry and trading, utility and decisions.
            </p>
            <KnowledgeTab admin={admin} />
          </>
        ) : loadError ? (
          <div className="sheet state-sheet"><p role="alert">Your reviewed players could not be loaded.</p>
            <button className="btn btn-line" onClick={retry}>Try again</button>
          </div>
        ) : players === null ? (
          <LoadingState label="Loading reviewed players…" />
        ) : tab === "plan" ? (
          <>
            <p className="lede">What to practise next, from the mistakes that keep coming back across your matches.</p>
            {playerId ? <PlanTab playerId={playerId} language={language} /> : null}
            {noPlayers ? (
              <div className="empty">
                <p>No reviewed matches yet. Add a match and pick a player, and the coach can compare your matches here.</p>
                <Link className="btn btn-fill" href="/upload">
                  Add match
                </Link>
              </div>
            ) : null}
          </>
        ) : (
          <>
            <ModelNotice />
            <p className="sr-only" role="status">{status}</p>
            {empty ? (
              <div className="ask-hello">
                <h2>What do you want to work on?</h2>
                <p>
                  {noPlayers
                    ? "You can ask how to play Ancient and Anubis now. Add a match to ask about your own play."
                    : "Ask about a habit across your matches, or how to play a site, a role or the economy. Answers cite the moment or the knowledge card they come from."}
                </p>
                {noPlayers ? (
                  <Link className="btn btn-line" href="/upload">
                    Add match
                  </Link>
                ) : null}
              </div>
            ) : (
              <section className="page-thread" aria-label="Questions and answers">
                {opened ? (
                  <SavedAnswer key={opened.id} row={opened} />
                ) : (
                  turns.map((x, i) => (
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
                  ))
                )}
              </section>
            )}

            {/* One composer, kept mounted: centred under the greeting when empty, docked under the thread after */}
            <div className={`page-ask${empty ? " is-empty" : ""}`} ref={askRef}>
              <form className="ask-row" onSubmit={onSubmit}>
                <div className="ask-field">
                  <label className="sr-only" htmlFor="coach-page-ask">
                    Question for the coach
                  </label>
                  <input
                    ref={inputRef}
                    className="field"
                    id="coach-page-ask"
                    placeholder={
                      opened
                        ? "Ask a new question"
                        : noPlayers
                          ? "Ask how to play Ancient or Anubis"
                          : "Ask about your matches or how to play a map"
                    }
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
                    <Icon name="send" />
                  </button>
                </div>
              </form>
              {/* Only while empty, so the pills never push answers off the screen */}
              {empty
                ? SUGGESTIONS.filter((g) => !noPlayers || g.label === "How to play").map((g) => (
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
                  ))
                : null}
            </div>
          </>
        )}
      </div>
    </main>
  );
}
