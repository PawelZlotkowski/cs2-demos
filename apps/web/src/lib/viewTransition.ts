"use client";

import { usePathname } from "next/navigation";
import { useLayoutEffect, type MouseEvent } from "react";
import { reducedMotion } from "@/lib/motion";

// Resolves the pending transition's update once the new route has rendered
let done: (() => void) | null = null;

/** Mounted once in the shell: ends a pending view transition when the route changes. */
export function ViewTransitionEnd() {
  const pathname = usePathname();
  useLayoutEffect(() => {
    done?.();
    done = null;
  }, [pathname]);
  return null;
}

/**
 * A match card opens the Studio by morphing its map into the radar stage (View Transitions API).
 * Falls back to the plain link for new-tab clicks, reduced motion and browsers without the API.
 */
export function morphToStudio(e: MouseEvent<HTMLAnchorElement>, source: Element | null, push: (href: string) => void) {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (!source || !("startViewTransition" in document) || reducedMotion()) return;
  e.preventDefault();
  const href = e.currentTarget.getAttribute("href") ?? "/";
  const root = document.documentElement;
  (source as HTMLElement).style.setProperty("view-transition-name", "match-stage");
  root.classList.add("vt-studio");
  let pushed = false;
  const go = () => {
    if (pushed) return;
    pushed = true;
    push(href);
  };
  const vt = document.startViewTransition(
    () =>
      new Promise<void>((resolve) => {
        done = resolve;
        go();
        // The page is frozen until this resolves; never hold it longer, even if the route is slow
        setTimeout(resolve, 700);
      }),
  );
  // A tab that renders no frames (in the background) never runs the update: skip the morph and go anyway
  setTimeout(() => {
    if (pushed) return;
    vt.skipTransition();
    go();
  }, 1000);
  vt.finished.finally(() => {
    (source as HTMLElement).style.removeProperty("view-transition-name");
    root.classList.remove("vt-studio");
  });
}
