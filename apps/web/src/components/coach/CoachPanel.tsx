"use client";

import { useEffect, useRef, useState, type FormEvent, type RefObject } from "react";
import { Icon } from "@/components/Icon";
import { api, ApiError } from "@/lib/api/client";
import type { CoachLanguage } from "@/lib/contracts";
import { reducedMotion } from "@/lib/motion";
import { CoachText, type CiteHandlers } from "./CoachText";
import { Feedback } from "./Feedback";

type Turn = {
  id: number;
  /** The round open when it was asked; shown as a tag on the match-wide thread */
  round: number | null;
  q: string;
  /** The complete answer from the final SSE event. */
  a: string;
  pending: boolean;
  /** Tool lookups reported while the coach works (SSE `step` events). */
  steps: string[];
  error?: boolean;
  verified?: boolean;
  source?: "agent" | "template";
  /** Ask history id once stored: feedback attaches to it */
  messageId?: number | null;
  /** Language the answer was asked in; a restored row without one reads in the current coach language */
  lang?: string;
};

type Props = CiteHandlers & {
  matchId: string;
  /** Ask requires a player whose match findings are available. */
  playerId?: string | null;
  /** A player is chosen and the review is still being written, so there are no findings yet. */
  analysing?: boolean;
  round: number;
  momentId?: string | null;
  language: CoachLanguage;
  t: number;
  knows: string;
  /** What the coach is looking at, shown on the ask bar: round, time, moment, view. */
  context: string[];
  suggestions: string[];
  inputRef: RefObject<HTMLInputElement | null>;
  placeholder: string;
  onAsk: () => void;
  /** The Ask tab is showing the thread. */
  visible: boolean;
  /** Turn to bring into view when the thread next shows, instead of the newest. */
  focusTurn: number | null;
  /** A finding or moment citation in this turn was followed. */
  onCiteAway: (turnId: number) => void;
  /** Seek for a time chip in a turn asked in another round: open that round first. */
  onSeekRound?: (round: number, t: number) => void;
};

const CITE_RE = /^(?:M\d+:F\d+|F\d+|m\d+|K\d+|t:\d+(?:\.\d+)?)$/;

/** True when every citation in the answer is a knowledge card (a how-to answer). */
function cardsOnly(answer: string): boolean {
  const refs = [...answer.matchAll(/\[([^\]]*)\]/g)].flatMap((m) => m[1].split(/\s*,\s*/)).filter((r) => CITE_RE.test(r));
  return refs.length > 0 && refs.every((r) => r.startsWith("K"));
}

/** What the coach is doing, from the tool it just called. */
export const STEP_LABELS: Record<string, string> = {
  list_rounds: "Reading the rounds",
  get_round_stats: "Reading the round stats",
  list_findings: "Looking through the findings",
  get_finding: "Reading a finding",
  get_round_timeline: "Reading the round timeline",
  get_player_state: "Checking the player at that time",
  get_player_history: "Checking earlier matches",
  search_knowledge: "Searching the map notes",
  request_clip: "Queueing a clip",
  list_matches: "Listing your matches",
  find_moments: "Looking through your matches",
  queue: "Waited for the GPU",
  waiting: "Waiting for the GPU, another job is running",
};

export function CoachPanel({
  matchId,
  playerId,
  analysing,
  round,
  momentId,
  language,
  t,
  knows,
  context,
  suggestions,
  inputRef,
  placeholder,
  onAsk,
  visible,
  focusTurn,
  onCiteAway,
  onSeekRound,
  ...cites
}: Props) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  // Read out by the one live node: thinking, ready or the error; never the restored history
  const [status, setStatus] = useState("");
  const threadRef = useRef<HTMLDivElement>(null);
  const nextId = useRef(1);
  const aborts = useRef(new Map<number, AbortController>());

  useEffect(() => {
    const open = aborts.current;
    return () => open.forEach((c) => c.abort());
  }, []);

  // Earlier questions on this match come back when the Studio opens again (A09)
  useEffect(() => {
    if (!playerId) return;
    let live = true;
    api
      .askHistory(matchId)
      .then((rows) => {
        if (!live) return;
        const earlier: Turn[] = rows
          .filter((r) => r.playerId === playerId && r.answer)
          // The API returns the rows oldest first, the order the thread shows them in
          .map((r) => ({
            id: nextId.current++,
            round: r.round ?? null,
            q: r.question,
            a: r.answer ?? "",
            pending: false,
            steps: [],
            source: r.source === "agent" || r.source === "template" ? r.source : undefined,
            messageId: r.id,
            lang: r.lang ?? undefined,
          }));
        setTurns((ts) => [...earlier, ...ts]);
      })
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [matchId, playerId]);

  // The thread is display:none outside Ask, so scroll only once it shows, or when a turn is added while it shows
  const shownAt = useRef({ visible: false, count: 0 });
  useEffect(() => {
    const was = shownAt.current;
    shownAt.current = { visible, count: turns.length };
    const th = threadRef.current;
    if (!th || !visible || (was.visible && turns.length <= was.count)) return;
    const all = th.querySelectorAll<HTMLElement>(".qa");
    const el = (!was.visible && focusTurn != null ? th.querySelector<HTMLElement>(`[data-turn="${focusTurn}"]`) : null) ?? all[all.length - 1];
    if (!el) return;
    const top = el.getBoundingClientRect().top - th.getBoundingClientRect().top + th.scrollTop;
    th.scrollTo({ top, behavior: was.visible && !reducedMotion() ? "smooth" : "auto" });
  }, [visible, turns.length, focusTurn]);

  const patch = (id: number, f: (x: Turn) => Turn) => setTurns((ts) => ts.map((x) => (x.id === id ? f(x) : x)));
  const fail = (id: number, msg: string) => {
    patch(id, (x) => ({ ...x, a: msg, pending: false, error: true }));
    setStatus(msg);
  };

  // The server answers one question per user at a time
  const busy = turns.some((x) => x.pending);

  async function ask(raw: string) {
    const question = raw.trim();
    if (!question || !playerId || busy) return;
    onAsk();
    setDraft("");
    const id = nextId.current++;
    setTurns((ts) => [...ts, { id, round, q: question, a: "", pending: true, steps: [], lang: language }]);
    setStatus("The coach is thinking");
    const ctl = new AbortController();
    aborts.current.set(id, ctl);
    let answered = false;
    try {
      await api.ask(
        matchId,
        playerId,
        { question, language, round, t, momentId: momentId ?? null, view: "radar" },
        (ev) => {
          if (ev.event === "step") {
            const label = STEP_LABELS[ev.data.tool] ?? `Using ${ev.data.tool}`;
            patch(id, (x) => ({ ...x, steps: [...x.steps, label] }));
          } else if (ev.event === "answer") {
            answered = true;
            patch(id, (x) => ({ ...x, a: ev.data.answer, pending: false, source: ev.data.source, verified: ev.data.verified, messageId: ev.data.messageId }));
            setStatus("Answer ready");
          } else {
            answered = true;
            fail(id, ev.data.detail);
          }
        },
        ctl.signal,
      );
      if (!answered) fail(id, "The coach stopped before answering.");
    } catch (e) {
      if (!ctl.signal.aborted)
        fail(
          id,
          e instanceof ApiError && e.status === 429
            ? "The coach is finishing the last answer. Try again in a moment."
            : e instanceof Error
              ? e.message
              : "The coach did not answer.",
        );
    } finally {
      aborts.current.delete(id);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void ask(draft);
  }

  // The whole match's thread; a suggestion hides once asked in the round it belongs to
  const asked = new Set(turns.filter((x) => x.round === round).map((x) => x.q));
  const open = suggestions.filter((q) => !asked.has(q));
  // A finding or moment citation moves the sheet to Analysis; the page offers the way back
  const away = (turnId: number, go?: (id: string) => void) =>
    go &&
    ((id: string) => {
      go(id);
      onCiteAway(turnId);
    });

  return (
    <div className="coach" id="coach" role="tabpanel" aria-labelledby="tab-ask">
      <p className="sr-only" role="status">{status}</p>
      <div className="thread" ref={threadRef}>
        {turns.length ? null : (
          <p className="thread-empty">Questions about this match collect here. Answers cite the findings and times they use.</p>
        )}
        {turns.map((x) => (
          <div className="qa" key={x.id} data-turn={x.id}>
            {x.round != null ? <div className="qr">Round {x.round}</div> : null}
            <div className="qq">{x.q}</div>
            <div className={`aa${x.error ? " err" : ""}`} lang={x.pending || x.error ? undefined : (x.lang ?? language)}>
              {x.pending ? (
                <span className="thinking">{x.steps.length ? `${x.steps[x.steps.length - 1]}…` : "Thinking…"}</span>
              ) : x.error ? (
                <><p>{x.a}</p><button className="btn btn-line" disabled={busy} onClick={() => void ask(x.q)}>Ask again</button></>
              ) : (
                <CoachText
                  text={x.a}
                  {...cites}
                  onFinding={away(x.id, cites.onFinding)}
                  onMoment={away(x.id, cites.onMoment)}
                  // The thread spans the match: a time in an answer belongs to the round it was asked in
                  onSeek={x.round != null && x.round !== round && onSeekRound ? (t) => onSeekRound(x.round!, t) : cites.onSeek}
                />
              )}
            </div>
            {x.pending && <button className="btn btn-line" onClick={() => { aborts.current.get(x.id)?.abort(); fail(x.id, "Answer stopped."); }}>Stop</button>}
            {!x.pending && x.source ? (
              <div className="aa-note">
                {x.source === "template"
                  ? "Written from the finding templates."
                  : x.verified
                    ? cardsOnly(x.a)
                      ? "Model answer, checked against the knowledge cards."
                      : "Model answer, checked against the findings."
                    : "Written by the coach model."}
              </div>
            ) : null}
            {!x.pending && !x.error && x.messageId ? (
              <Feedback matchId={matchId} target={String(x.messageId)} kind="answer" />
            ) : null}
          </div>
        ))}
      </div>
      <div className="coach-body">
        {playerId && open.length ? (
          <ul className="qs" aria-label="Suggested questions">
            {open.map((q) => (
              <li key={q}>
                <button type="button" className="q" disabled={busy} onClick={() => void ask(q)}>
                  {q}
                </button>
              </li>
            ))}
          </ul>
        ) : null}
        {/* The ask bar states its context instead of greeting: the coach already knows the moment. */}
        <form className="ask-row" onSubmit={onSubmit}>
          <p className="ask-ctx" title={knows}>
            <span className="sr-only">{knows}</span>
            {context.map((c, i) => (
              <span key={i} aria-hidden>
                {c}
              </span>
            ))}
          </p>
          <div className="ask-field">
            <label className="sr-only" htmlFor="coach-ask">
              Question about this round
            </label>
            <input
              ref={inputRef}
              className="field"
              id="coach-ask"
              placeholder={placeholder}
              disabled={!playerId}
              autoComplete="off"
              aria-keyshortcuts="/"
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              onFocus={onAsk}
            />
            <button type="submit" className="ask-send" aria-label="Send question" disabled={!playerId || !draft.trim() || busy}>
              <Icon name="send" />
            </button>
          </div>
        </form>
        {playerId ? null : (
          <div className="proto-note">
            {analysing
              ? "The coach can answer once this review is ready. The replay works already."
              : "Pick a player to analyse so the coach can answer from their findings."}
          </div>
        )}
      </div>
    </div>
  );
}
