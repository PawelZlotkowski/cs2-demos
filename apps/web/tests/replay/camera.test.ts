import assert from "node:assert/strict";
import { test } from "node:test";
import { fightBounds, type Track } from "../../src/lib/replay/camera";

const track = (pts: [t: number, rx: number, ry: number, alive?: boolean][]): Track => ({
  t: pts.map((p) => p[0]),
  rx: pts.map((p) => p[1]),
  ry: pts.map((p) => p[2]),
  alive: pts.map((p) => p[3] ?? true),
});

const tracks = new Map<string, Track>([
  ["me", track([[0, 0, 0], [10, 400, 400], [12, 420, 400], [20, 900, 900]])],
  ["foe", track([[10, 600, 520], [12, 640, 540, false]])],
  ["far", track([[11, 50, 50]])],
]);

test("frames only the named players inside the window, padded", () => {
  assert.deepEqual(fightBounds(tracks, ["me", "foe"], 9, 13, 50, 0), { x: 350, y: 350, w: 300, h: 220 });
});

test("never zooms in past the minimum side, centred on the fight", () => {
  assert.deepEqual(fightBounds(tracks, ["me"], 9, 13, 10, 360), { x: 230, y: 220, w: 360, h: 360 });
});

test("nothing in the window gives no box", () => {
  assert.equal(fightBounds(tracks, ["me", "nobody"], 30, 40), null);
});
