/** Shaped silhouettes keep loading distinct from empty data; with motion on, a sheen crosses them (pages.css). */
export function LoadingState({ label, shape = "rows" }: {
  label: string;
  shape?: "rows" | "folder" | "stage";
}) {
  return <div className="loading-state" data-shape={shape} role="status">
    <span className="sr-only">{label}</span>
    <div aria-hidden="true" className="loading-shape"><i /><i /><i /></div>
  </div>;
}

/** The Studio's three columns while a match loads: from the route's loading.tsx on click, then from the page. */
export function StudioLoading() {
  return <main id="content" className="studio studio-loading">
    <LoadingState label="Loading review moments…" /><LoadingState shape="stage" label="Loading the replay…" />
    <LoadingState label="Loading coach analysis…" />
  </main>;
}
