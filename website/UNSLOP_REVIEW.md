# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the QA screenshots desktop-home.png, tablet-text-200.png and phone-text-250.png. Three screenshots opened.

## Audit and fixes

- Surfaces and color: one neutral paper ramp, one correction-red accent. First pass had a ruled-line background on the application and chart cards; the rules ran through body text and read as strike-through. Removed.
- Type: headings at weight 400, body at 400 with 500 for labels, sentence case throughout, tabular figures. No uppercase tracked labels, no italic emphasis.
- Icons: none used. No emoji.
- Spacing: 4px grid (8, 16, 24, 32, 48). Cards share one padding of 24.
- Copy: no greetings, exclamation marks or hype words. Every count carries its denominator.
- Components (chart): one series in muted grey, one accent mark for the 60 percent floor. First pass placed the count label at the end of each bar, where the floor line crossed the A3T(search) clean label. Labels moved to a fixed column at the end of the track.
- Landing and hero: no pill badge, one primary action (Open the sentence checker).
- Visuals: no decorative images; the only visuals are the margin needles and the gate chart.
- Motion: one user-started, finite playback; hidden under reduced motion. No pulse, parallax or hover scale.
- Enlarged text: at 250 percent on a phone, the verdict word and long heading words overflowed the viewport. Heading and verdict sizes now clamp to the viewport, and headings may wrap inside a word as a last resort.

## Template look check

The page uses its own nouns (typing slips, swaps, adjacent keys, worst-case margin), the typewriter heading face from the perturbation world and the margin needle signature, so it does not read as a stock study template.

## Result

QA after the fixes: 39 of 39 checks pass.
