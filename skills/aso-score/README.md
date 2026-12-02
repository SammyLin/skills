# aso-score

English · [繁體中文](README.zh-TW.md)

Scores an App Store or Google Play listing the way AppTweak's ASO Score does, without an AppTweak
account. Each element (name, subtitle, promotional text, description, screenshots, preview video,
size, ratings, last update) gets a red, yellow or green light; those roll up into Texts, Visuals and
Details sub-scores and an overall score.

The rules were reverse-engineered by testing a real listing in AppTweak's ASO Report, and the script
matches AppTweak's sub-scores exactly and its overall score within 1 point on the apps tested. It then ranks the three fixes that raise the score
most and recomputes the score after each, so you know what a longer subtitle or a preview video is
worth before you ship it. It also catches keyword-field mistakes (spaces, words already in the name,
over 100 characters) and copy that goes past a field's limit.

Works on a store URL, an App ID or package name, or draft copy. Google Play thresholds are
provisional until calibrated.

In Claude Code use `/aso-score`, or say "what's the ASO score of this app" or "check this listing
before I submit".

MIT.
