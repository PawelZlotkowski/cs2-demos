import assert from "node:assert/strict";
import test from "node:test";
import { bucketLabel } from "../../src/components/coach/ChatHistory";

test("sidebar buckets follow calendar days, not 24-hour spans", () => {
  const now = new Date(2026, 11, 1, 0, 30);
  assert.equal(bucketLabel(new Date(2026, 11, 1, 0, 5), now), "Today");
  assert.equal(bucketLabel(new Date(2026, 10, 30, 23, 50), now), "Yesterday");
  assert.equal(bucketLabel(new Date(2026, 10, 25, 12), now), "Previous 7 days");
  assert.equal(bucketLabel(new Date(2026, 10, 24, 12), now), "Previous 30 days");
  assert.equal(bucketLabel(new Date(2026, 9, 31, 12), now), "October");
  assert.equal(bucketLabel(new Date(2025, 9, 31, 12), now), "October 2025");
});
