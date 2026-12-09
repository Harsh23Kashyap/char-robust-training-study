import { downloadJson } from "./export";
import type { StudyData } from "./data";

type Outcome = { clean: number; exhaustive: number };
type Row = { idx: number; label: number; normal: Outcome; a3t_search: Outcome };
type Method = "normal" | "a3t_search";

export function mountDiagnostic(root: HTMLElement, rows: Row[], data: StudyData, inspect: (idx: number) => void): void {
  let method: Method = "a3t_search";
  let label = "all";
  let exhaustive = true;
  const name = () => method === "normal" ? "Normal training" : "A3T(search)";
  const metric = () => exhaustive ? "exhaustive" : "clean";
  const selectedRows = () => rows.filter(r => label === "all" || r.label === Number(label));
  const count = (list: Row[], key: "clean" | "exhaustive") => list.reduce((n, r) => n + r[method][key], 0);

  root.innerHTML = `<div class="diagnostic-heading"><div><p class="diagnostic-eyebrow">Saved-output diagnostic · 300 sentences · seed 0</p><h2>Does the model distinguish the classes?</h2></div><a href="#checker">Inspect a sentence ↓</a></div>
    <div class="diagnostic-controls"><fieldset><legend>Model</legend><div><button data-method="a3t_search">A3T(search)</button><button data-method="normal">Normal training</button></div></fieldset>
    <fieldset><legend>Correctness</legend><div><button data-score="exhaustive">Under every slip</button><button data-score="clean">Original sentence</button></div></fieldset>
    <fieldset><legend>Gold label</legend><div><button data-label="all">Both classes</button><button data-label="1">Positive</button><button data-label="0">Negative</button></div></fieldset></div>
    <div class="diagnostic-body"><aside class="diagnostic-ledger" aria-live="polite"></aside><div><div class="case-mosaic" role="group" aria-label="Saved sentences; arrow keys move between cells"></div><p class="mosaic-legend"><span class="key-correct"></span>Correct <span class="key-wrong"></span>Wrong · one square per saved sentence</p><p class="muted small">Arrow keys move between squares. Select a square to inspect its original and worst-slip outcomes below. Review text is withheld.</p></div></div>
    <div class="diagnostic-footer"><p>Read accuracy beside class coverage. A constant answer can survive every allowed edit and still fail every example of the other class.</p><button class="primary" data-diagnostic-export>Export diagnostic</button></div>`;
  const mosaic = root.querySelector<HTMLElement>(".case-mosaic")!;
  const ledger = root.querySelector<HTMLElement>(".diagnostic-ledger")!;

  function render(): void {
    const list = selectedRows();
    root.querySelectorAll<HTMLButtonElement>("[data-method]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.method === method)));
    root.querySelectorAll<HTMLButtonElement>("[data-score]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.score === metric())));
    root.querySelectorAll<HTMLButtonElement>("[data-label]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.label === label)));
    mosaic.innerHTML = list.map((r, i) => `<button class="case-cell ${r[method][metric()] ? "correct" : "wrong"}" data-case="${r.idx}" tabindex="${i === 0 ? 0 : -1}" aria-label="Sentence ${r.idx}, gold ${r.label ? "positive" : "negative"}, ${r[method][metric()] ? "correct" : "wrong"}; inspect sentence"></button>`).join("");
    const correct = count(list, metric());
    const positivePredictions = rows.filter(r => (r[method].clean ? r.label : 1 - r.label) === 1).length;
    const byClass = [1, 0].map(l => {
      const subset = rows.filter(r => r.label === l);
      return `<tr><th scope="row">${l ? "Positive" : "Negative"}</th><td>${count(subset, metric())} / ${subset.length}</td></tr>`;
    }).join("");
    ledger.innerHTML = `<p>${name()} · ${exhaustive ? "under every slip" : "original sentence"}</p><p class="diagnostic-score">${correct}<span> / ${list.length}</span></p><p>${(100 * correct / list.length).toFixed(1)}% correct in this selection</p><table><caption>Correct by gold class, all 300 sentences</caption><thead><tr><th>Gold label</th><th>Correct / total</th></tr></thead><tbody>${byClass}</tbody></table><p class="prediction-readout">Original predictions: ${positivePredictions} positive, ${rows.length - positivePredictions} negative.</p><p class="diagnostic-conclusion">${positivePredictions === 0 || positivePredictions === rows.length ? "One answer for every sentence. This run fails the class-coverage sanity check." : "Both classes are predicted. That alone does not establish useful robustness."}</p><p class="small muted">Direct counts from the saved development rows. No confidence interval or new test-set result is implied.</p>`;
  }
  root.addEventListener("click", e => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button");
    if (!b) return;
    if (b.dataset.case !== undefined) { inspect(Number(b.dataset.case)); return; }
    if (b.dataset.method) method = b.dataset.method as Method;
    if (b.dataset.score) exhaustive = b.dataset.score === "exhaustive";
    if (b.dataset.label) label = b.dataset.label;
    if (b.hasAttribute("data-diagnostic-export")) {
      const list = selectedRows();
      downloadJson("robustness-diagnostic.json", { diagnostic: { method, gold_label: label, metric: metric(), selected: list.length, correct: count(list, metric()), positive_predictions: rows.filter(r => (r[method].clean ? r.label : 1 - r.label) === 1).length } }, data, ["C2", "C3", "C4"]);
      return;
    }
    render();
  });
  mosaic.addEventListener("keydown", e => {
    const buttons = Array.from(mosaic.querySelectorAll<HTMLButtonElement>("button"));
    const i = buttons.indexOf(e.target as HTMLButtonElement);
    const columns = matchMedia("(max-width: 640px)").matches ? 10 : 20;
    const step: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: columns, ArrowUp: -columns };
    if (i < 0 || !(e.key in step)) return;
    e.preventDefault();
    const next = buttons[Math.max(0, Math.min(buttons.length - 1, i + step[e.key]))];
    buttons[i].tabIndex = -1; next.tabIndex = 0; next.focus();
  });
  render();
}
