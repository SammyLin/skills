# Adaptive UI: one layout set for every shape of data

Designs are usually drawn from the ideal record: every field filled, every source present, a
long clean history. Real records are not like that. Some fields are unknown, some sources do
not exist, some histories are one point long. Do not design a special layout each time an odd
record turns up. Write rules that pick the layout from the data, build components that follow
them, and check every case in a state matrix.

## 1. Tell the kinds of missing apart

Before drawing anything, check the data model can say which of these it is. If it cannot, that
is a backend task, not something to paper over in the UI.

| Data says | Meaning | UI |
|---|---|---|
| A value | Known | Show it. |
| Unknown | It may exist, we don't have it | Keep the slot. Show 「—」 with a small 「尚無資料」 and, where users can help, a way to supply it (report, upload, edit). |
| Does not apply | Confirmed it does not exist (not sold there, no such option) | Remove the slot and say so once in a heading or label (「僅在 A 提供」), not with an empty cell. |
| Failed to load | Network or server problem | The error state from SKILL.md step 8. Never shown as unknown or empty. |

- **Unknown is not "none".** No price yet does not mean not sold; no sale on record does not
  mean there was no sale. Only switch to the single-source or "does not apply" layout when the
  data confirms it.
- **Do not claim a negative from incomplete data.** Write 「尚無特價紀錄」 / "No record yet",
  not 「近一年沒有特價」 / "Never discounted", unless the record is known to be complete for that
  period.
- **Zero is not news.** A count of 0 is not shown in an accent or warning colour and is not a
  headline; turn it into a neutral sentence or hide it.

## 2. Show only what exists

- **Conditional fields collapse.** Secondary facts (original price, saving, member price, limit
  per person, out of stock, end date) appear only when present. No reserved blank lines, no
  「原價 —」. Primary slots that users compare (the two columns of a comparison) keep their place
  even when empty, per section 1.
- **Labels for what is there.** A legend lists only series actually drawn; a filter lists only
  options with results; a badge appears only when its condition is true.
- **Fallbacks for identity.** Missing name → a readable stand-in with type and id
  (「商品 #1234」), never a bare id that could be mistaken for another. Missing image → the
  standard placeholder in the same box, plus an add-photo entry if users can contribute.

## 3. Colour and emphasis follow meaning

- A colour means one thing everywhere (sale price red, regular price default text), whatever
  the source, the column or the screen. Do not colour by where data came from.
- Emphasis is for what helps the user decide. A missing value, a zero or a placeholder is never
  emphasised.

## 4. Charts earn their place

Pick the visual from how much the data actually says:

| History | Show |
|---|---|
| None | No chart. No empty axes. |
| One event, no other change (one sale period) | A compact period line: start and end dates, current state (「特價至 12/18」), and a one-line count. |
| Flat (value never changed) | One line of text (「價格未變動，自 11/7 起記錄」). |
| Enough changes to show a trend | The full chart, with range filters. |

- **Never invent data.** A line starts at the first real record; it is not extended backwards,
  interpolated across gaps or padded to fill the selected range.
- **Say where data starts.** When the selected range (6 months) is longer than the history,
  draw only what exists and add a short note (「自 11/7 起記錄」) rather than a mostly blank chart.
- **Keep the way in.** A simplified view still links to the full record when there is one.

## 5. Controls adapt to space, not to data

- A control keeps its size when the data around it changes. A range picker does not grow or
  shrink because the legend beside it has one series or two.
- Combine on one row (filter + legend) when it fits; when it does not (small phone, large
  Dynamic Type / font scale), wrap to two rows. Never squeeze, truncate or shrink text to fit.
- Test the wrap at the largest text size on the smallest supported screen.

## 6. Build it as rules, not cases

- Components take the data and decide their own layout (price block, history block, period
  line). No `if id == …` and no screen built for one record.
- Write the rules next to the components in DESIGN.md: when a slot shows, hides or holds a
  placeholder; when a section switches layout.
- Keep the app's existing illustration, colours and entry points; adaptive means the content
  decides the layout, not that the style changes.

## 7. State matrix

List every combination the data allows as rows, the rule for each, and a fixture or preview
for each (SwiftUI `#Preview`, Compose `@Preview`, or test data loaded by a debug flag). Check
both platforms against the same list and screenshot every row (SKILL.md step 10). Start from
this and add what your data has:

| Case | Rule |
|---|---|
| All sources have a value | Full layout (e.g. two columns). |
| Every source has its own variant (sale, discount, badge) | Each shows its own. |
| Only one source has the variant | Emphasis only there. |
| None has the variant | All in the default style. |
| One source unknown | Keep its slot, 「—」, contribute entry. |
| Confirmed single source | Single-column layout with a 「僅在 …」 label. |
| Everything unknown | Contribute entry as the main content. |
| Temporarily unavailable (out of stock) | Status shown, values kept. |
| Sources differ in timing (different end dates) | Each shows its own dates. |
| No history | No chart. |
| One event in history | Period line. |
| No change in history | One line of text. |
| Many changes | Full chart. |
| History shorter than the range | Real start date noted. |
| Missing name or image | Fallback plus contribute entry. |
| Longest text, largest font, smallest screen | Wraps, nothing clipped. |

Every derived fact (lowest price in a year, count of sales, "only at", "ends on") is computed
from the real data and tested against fixtures, including the incomplete ones.
