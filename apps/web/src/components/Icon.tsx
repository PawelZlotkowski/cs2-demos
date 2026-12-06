// One icon set for the chrome: a 16 grid, 1.5 stroke, round ends, so every glyph reads at the same weight
const PATHS = {
  plus: "M8 3.25v9.5M3.25 8h9.5",
  send: "M8 12.75V3.5M3.75 7.5 8 3.25l4.25 4.25",
  menu: "M2.75 5.5h10.5M2.75 10.5h10.5",
  close: "M4.25 4.25l7.5 7.5M11.75 4.25l-7.5 7.5",
  chat: "M8 2.75c2.9 0 5.25 1.9 5.25 4.5S10.9 11.75 8 11.75c-.55 0-1.08-.07-1.58-.2L3.5 13.1l.62-2.42A4.07 4.07 0 0 1 2.75 7.25c0-2.6 2.35-4.5 5.25-4.5Z",
  compose: "M13 8.75v3a1.25 1.25 0 0 1-1.25 1.25h-7.5A1.25 1.25 0 0 1 3 11.75v-7.5A1.25 1.25 0 0 1 4.25 3h3M10.9 2.85a1.2 1.2 0 0 1 1.7 1.7L8.25 8.9 6.5 9.5l.6-1.75Z",
  target: "M8 13.25A5.25 5.25 0 1 0 8 2.75a5.25 5.25 0 0 0 0 10.5ZM8 10.25a2.25 2.25 0 1 0 0-4.5 2.25 2.25 0 0 0 0 4.5Z",
  book: "M8 4.5C6.4 3.35 4.65 3.15 2.75 3.75v8.75c1.9-.6 3.65-.4 5.25.75m0-8.75c1.6-1.15 3.35-1.35 5.25-.75v8.75c-1.9-.6-3.65-.4-5.25.75m0-8.75v8.75",
  sidebar: "M3.75 2.75h8.5a1 1 0 0 1 1 1v8.5a1 1 0 0 1-1 1h-8.5a1 1 0 0 1-1-1v-8.5a1 1 0 0 1 1-1ZM6.25 2.75v10.5",
  user: "M8 8.25a2.75 2.75 0 1 0 0-5.5 2.75 2.75 0 0 0 0 5.5ZM2.75 13.5c.6-2.3 2.75-3.75 5.25-3.75s4.65 1.45 5.25 3.75",
  check: "M3.5 8.5l3 3 6-7",
  chevron: "M6 3.5 10.5 8 6 12.5",
  // Bare glyph: it sits inside a filled bead (the coach source tile)
  info: "M8 7.25v4.5M8 4.5v.01",
  settings: "M2.75 5h6M12.25 5h1M2.75 11h1M6.75 11h6.5M10.75 3.5v3M5.25 9.5v3",
  shield: "M8 2.75 3.25 4.5v3.6c0 2.9 2 4.6 4.75 5.4 2.75-.8 4.75-2.5 4.75-5.4V4.5Z",
  flask: "M6.25 2.75h3.5M6.75 2.75v3.6L3.4 11.9a1 1 0 0 0 .86 1.35h7.48a1 1 0 0 0 .86-1.35L9.25 6.35v-3.6",
  logout: "M6.25 13.25H4A1.25 1.25 0 0 1 2.75 12V4A1.25 1.25 0 0 1 4 2.75h2.25M10.5 11l3-3-3-3M13.25 8H6.5",
} as const;

export type IconName = keyof typeof PATHS;

export function Icon({ name, size = 16, className }: { name: IconName; size?: number; className?: string }) {
  return (
    <svg
      className={className ? `icon ${className}` : "icon"}
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.5}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
