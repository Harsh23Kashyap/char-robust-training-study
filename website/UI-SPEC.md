# UI spec: A3T character-level check

## Audience and job

A reader who knows program analysis or adversarial NLP and has a few minutes. The page has one job: show what A3T (Zhang, Albarghouthi and D'Antoni, ICML 2020) set out to do, what our reduced-scale reimplementation measured on 300 development sentences, why our planned extension stopped at its gate, and let the reader open any one of those 300 sentences and see how each model fared against the worst case of the perturbation space.

## Direction

- Product: a study page that lets a reader check a robustness result sentence by sentence.
- Character: exact, sober, a little dry.
- World: a typist's proof sheet. The perturbation space is about typing slips (two letters swapped, one key hit beside the right one), so the page borrows the ruled sheet, the margin and the red correction pen.
- Moment: the margin needle chart for the selected sentence, and the one bar chart of gate counts.
- Signature: the margin needle. Each method's exact worst-case margin is a needle from a zero line: right of the line means the worst perturbation still leaves the prediction correct, left means some swap or adjacent-key slip flips it.

## Type pairing

American Typewriter for headings (the world, used only at heading sizes, weight 400), Charter for text, with Georgia and serif fallbacks. Numbers use tabular figures. Sentence case everywhere, no uppercase tracked labels.

## Palette with contrast

Light: paper #f4f4f1, card #ffffff, ink #22252a (13.95 to 1 on paper), muted #535860 (6.5 to 1), correction red accent #a81848 (6.6 to 1 on paper, 7.27 to 1 on card), rule line #7d828a (3.87 to 1 on card, ui). Dark: paper #17191c, card #202328, ink #e9e7e2, muted #a7acb3, accent #f28dab, rule #80868e. Every pair is listed in palette.json. The accent appears on the needle for the flipped case, the active control and the gate floor line; nothing else is red.

## Spacing

4px grid: 8, 16, 24, 32, 48. Cards pad 24. Section headings 48 above, 8 below.

## Layout archetype

Proof sheet split. First screen: question, primary result with denominators, the control result, the saved example (one sentence card) and the action that opens the application. Below: the application view, then disclosures for the paper, the reproduction, the extension, methods and limits, evidence, and sources and licenses. Single column at 200 and 250 percent text.

## Signature visualisation

Margin needle, drawn in SVG from public/data.json, one row per method, zero line in rule grey, needle in ink when the worst case holds and in accent when it flips. No digits on the needles; the margin sign is the evidence. The one measured chart is a horizontal bar chart of the gate counts out of 300 with the 60 percent floor marked.

## Control states

Buttons and selects at least 44px, a 3px focus ring in currentColor, the selected filter shown by aria-pressed and a filled accent background. Disabled states are not used. Loading uses aria-busy on the status line; failure shows an explained error and a Retry button.

## Motion

One user-started walk through the filtered sentences (Play), 600 ms per step, finite, stops at the end, pauses on a hidden tab, Pause button visible while it runs. Under reduced motion the Play button is hidden and the last state is shown at once.

## Copy tone

Plain, specific, denominators on every count. The inconclusive result is said in the first line. No hype words, no exclamation marks.

## Review text

The SST-2 sentences are lowercased movie review fragments. Full personal names cannot be found reliably in lowercased text, so the site shows no sentence text, only the sentence position, its gold label and each model's outcome. The page says so.

## References used

1. The paper's Table 5 layout (method rows, clean and exhaustive columns): decided the comparison card shows the two measures side by side per method.
2. Typist correction sheets with a ruled margin: decided the paper tone, the ruled rules and the single red accent.
3. Unslop by Damir Sokolovsky, signs list: decided sentence-case labels, weights 400 and 500 only, one accent used sparingly, no gradients or glows.
4. GLUE SST-2 dev file format (index, sentence, label): decided the case selector works by position and label only.
