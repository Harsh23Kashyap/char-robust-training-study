import "./base.css";
import "./site.css";
import { mountDiagnostic } from "./diagnostic";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

interface Outcome { clean: number; exhaustive: number; margin: number }
interface Row { idx: number; label: number; normal: Outcome; a3t_search: Outcome }
interface Gate { clean: number; exhaustive: number; n: number }
type Data = StudyData & { rows: Row[]; gate: Record<"normal" | "a3t_search", Gate> };

const PREFS_KEY = "a3t-char-check-prefs";
const SAVED_EXAMPLE = 4;
const METHODS = [
  { key: "normal", name: "Normal training" },
  { key: "a3t_search", name: "A3T(search)" },
] as const;
const FILTERS: { key: string; label: string; test: (r: Row) => boolean }[] = [
  { key: "all", label: "All sentences", test: () => true },
  { key: "normal-flipped", label: "Normal right, then flipped by a slip", test: (r) => r.normal.clean === 1 && r.normal.exhaustive === 0 },
  { key: "normal-holds", label: "Normal holds every slip", test: (r) => r.normal.exhaustive === 1 },
  { key: "a3t-wrong", label: "A3T(search) wrong", test: (r) => r.a3t_search.clean === 0 },
];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const el = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const labelName = (l: number) => (l === 1 ? "positive" : "negative");

function verdict(o: Outcome): string {
  if (o.clean === 0) return "wrong on the original sentence";
  if (o.exhaustive === 0) return "right on the original, flipped by its worst slip";
  return "right on the original and on every slip";
}

// Needle length grows with the margin and is capped at the edge; the sign is the evidence, so no digits are drawn.
function needle(o: Outcome, name: string): string {
  const w = 320, mid = w / 2, cap = 2;
  const len = (0.12 + 0.88 * Math.min(1, Math.abs(o.margin) / cap)) * (mid - 12);
  const holds = o.margin > 0;
  const x2 = holds ? mid + len : mid - len;
  const desc = `${name}: worst-case margin ${holds ? "above" : "below"} zero, so the worst slip ${holds ? "leaves the answer correct" : "makes the answer wrong"}`;
  return `<svg class="needle" viewBox="0 0 ${w} 44" role="img" aria-label="${desc}">
    <line class="axis" x1="8" y1="30" x2="${w - 8}" y2="30"/>
    <line class="zero" x1="${mid}" y1="6" x2="${mid}" y2="40"/>
    <line class="${holds ? "hold" : "flip"}" x1="${mid}" y1="22" x2="${x2}" y2="22" stroke-linecap="round"/>
    <circle class="${holds ? "hold-dot" : "flip-dot"}" cx="${x2}" cy="22" r="5"/>
    <text x="10" y="42" class="tick">flipped</text><text x="${w - 10}" y="42" class="tick" text-anchor="end">holds</text>
  </svg>`;
}

function caseCard(r: Row, heading: string): string {
  const parts = METHODS.map((m) => {
    const o = r[m.key];
    return `<div class="method"><h4>${m.name}</h4><p>${verdict(o)}</p>${needle(o, m.name)}</div>`;
  }).join("");
  return `<article class="case"><h3>${heading}</h3><p class="muted">Gold label: ${labelName(r.label)}</p><div class="stack-grid">${parts}</div></article>`;
}

function chart(data: Data): string {
  const bars = [
    { name: "Normal, clean", v: data.gate.normal.clean },
    { name: "Normal, exhaustive", v: data.gate.normal.exhaustive },
    { name: "A3T(search), clean", v: data.gate.a3t_search.clean, floor: true },
    { name: "A3T(search), exhaustive", v: data.gate.a3t_search.exhaustive },
  ];
  const n = data.gate.normal.n;
  const rows = bars.map((b, i) => {
    const y = 12 + i * 52, wbar = (b.v / n) * 360;
    const floor = b.floor ? `<line class="floor" x1="${200 + 0.6 * 360}" y1="${y - 6}" x2="${200 + 0.6 * 360}" y2="${y + 30}"/><text class="tick floor-label" x="${200 + 0.6 * 360 + 6}" y="${y - 2}">60 percent floor</text>` : "";
    return `<text class="bar-label" x="0" y="${y + 18}">${b.name}</text>
      <rect class="track" x="200" y="${y}" width="360" height="24" rx="2"/>
      <rect class="bar" x="200" y="${y}" width="${wbar}" height="24" rx="2"/>
      <text class="bar-value" x="568" y="${y + 18}">${b.v} of ${n}</text>${floor}`;
  }).join("");
  return `<svg class="gate-chart" viewBox="0 0 680 220" role="img" aria-label="Gate counts out of ${n}: Normal clean ${data.gate.normal.clean}, Normal exhaustive ${data.gate.normal.exhaustive}, A3T(search) clean ${data.gate.a3t_search.clean}, A3T(search) exhaustive ${data.gate.a3t_search.exhaustive}">${rows}</svg>`;
}

function render(data: Data): void {
  const byIdx = new Map(data.rows.map((r) => [r.idx, r]));
  el("#saved-card").innerHTML = caseCard(byIdx.get(SAVED_EXAMPLE)!, `Development sentence ${SAVED_EXAMPLE}`);
  el("#chart").innerHTML = chart(data);

  const prefs = readPrefs(PREFS_KEY, { filter: "all", idx: SAVED_EXAMPLE });
  let filter = FILTERS.some((f) => f.key === prefs.filter) ? prefs.filter : "all";
  let current = byIdx.has(Number(prefs.idx)) ? Number(prefs.idx) : SAVED_EXAMPLE;
  const filters = el("#filters"), pick = el<HTMLSelectElement>("#pick"), compare = el("#compare");

  filters.innerHTML = FILTERS.map((f) => `<button type="button" data-filter="${f.key}" aria-pressed="false">${f.label}</button>`).join("");
  const visible = () => data.rows.filter(FILTERS.find((f) => f.key === filter)!.test);

  function show(idx: number): void {
    current = idx;
    pick.value = String(idx);
    compare.innerHTML = caseCard(byIdx.get(idx)!, `Development sentence ${idx}`);
    writePrefs(PREFS_KEY, { filter, idx });
  }
  function applyFilter(key: string): void {
    filter = key;
    filters.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === key)));
    const list = visible();
    pick.innerHTML = list.map((r) => `<option value="${r.idx}">Sentence ${r.idx}, gold ${labelName(r.label)}</option>`).join("");
    show(list.some((r) => r.idx === current) ? current : list[0].idx);
    playback = makePlayback();
  }

  const playBtn = el<HTMLButtonElement>("#play"), pauseBtn = el<HTMLButtonElement>("#pause"), playState = el("#playstate");
  function makePlayback(): Playback {
    playback?.pause();
    const list = visible();
    return new Playback(list.length, 600, (i) => show(list[i].idx), (s) => {
      playState.textContent = s;
      playBtn.hidden = s === "playing";
      pauseBtn.hidden = s !== "playing";
    });
  }
  let playback: Playback | undefined;

  filters.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-filter]");
    if (b) applyFilter(b.dataset.filter!);
  });
  pick.addEventListener("change", () => show(Number(pick.value)));
  playBtn.addEventListener("click", () => {
    const list = visible();
    playback!.jump(Math.max(0, list.findIndex((r) => r.idx === current)));
    playback!.play();
  });
  pauseBtn.addEventListener("click", () => playback?.pause());
  if (reducedMotion.matches) playBtn.hidden = true;

  el("#export").addEventListener("click", () => {
    const r = byIdx.get(current)!;
    const sign = (m: number) => (m > 0 ? 1 : -1);
    downloadJson(`a3t-char-case-${r.idx}.json`, {
      setting: "GLUE SST-2 development sentences, first 300, seed 0, reduced-scale PyTorch reimplementation",
      cases: [{
        idx: r.idx, label: r.label,
        normal: { clean: r.normal.clean, exhaustive: r.normal.exhaustive, margin_sign: sign(r.normal.margin) },
        a3t_search: { clean: r.a3t_search.clean, exhaustive: r.a3t_search.exhaustive, margin_sign: sign(r.a3t_search.margin) },
      }],
    }, data, ["C2", "C3", "C4"]);
  });

  applyFilter(filter);
  mountDiagnostic(el("#diagnostic"), data.rows, data, (idx) => {
    applyFilter("all");
    show(idx);
    el("#checker").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
    pick.focus({ preventScroll: true });
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.rows) || !data.gate) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

el("#retry").addEventListener("click", () => void start());
void start();
