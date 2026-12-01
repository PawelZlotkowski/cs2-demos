import Link from "next/link";
import { ApiError } from "@/lib/api/client";

/** Shared "nothing here" page body: says what is missing and links back to the library. */
export function NotFound({ title, detail }: { title: string; detail: string }) {
  return (
    <main id="content" className="main state-page"><section className="sheet state-sheet">
      <h1>{title}</h1>
      <p className="lede">{detail}</p>
      <Link className="btn btn-fill" href="/matches">View matches</Link>
    </section>
    </main>
  );
}

/** True for an API 404. */
export const isNotFound = (e: unknown) => e instanceof ApiError && e.status === 404;
