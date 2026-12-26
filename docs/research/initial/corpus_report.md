# Corpus Report -- jmail `sent` archive CSV

**Project:** Epstein-corpus stylometric analysis (authentication-oriented)
[REDACTED — reproduction requires the separately held original archive and parser]
**All processing performed locally; no corpus data was sent to any external service.**

---

## 1. Dataset structure

| Field | Value |
|---|---|
| Data rows in export | 14,091 |
| Rows carrying message bodies | 4,407 |
| Rows that are export artifacts (empty bodies) | 9,684 |
| Artifact rows dropped among body-bearing (misaligned sender fields) | 21 |
| Rows used for parsing | 4,386 |
| Pure-Epstein-sender rows (his outbound) | 2,550 |
| Mixed thread rows (both parties as senders) | 1,836 |

Columns present: `sender_name, sender_email, receiver_name, receiver_email,
subject, body, date,` four `other_links` columns, then ~100 trailing empty
columns (export noise). Date coverage of parsed Epstein messages:
2002-12-07 to 2019-07-06.

**Export artifacts.** 9,684 rows (68.7%)
have empty bodies and sender fields that are line-fragments of contact
signatures (e.g. a correspondent's postal address broken across rows). These
are CSV-export corruption, not messages, and were removed. A further
21 body-bearing rows had misaligned sender
fields (e.g. `----- Original Message ----` in the sender column) and were
dropped.

**Two authorship eras / accounts.** The archive contains two Epstein sending
accounts:

1. `jeeproject@yahoo.com` -- 2002-2008, Yahoo webmail era -- 1764 attributed messages
2. `jeevacation@gmail.com` -- 2013-2019, BlackBerry 10 era -- 458 attributed messages

## 2. Distinguishing Epstein-authored text from other people's writing

The archive is a *sent-folder* export, but individual rows frequently contain
entire threads, quoted replies, forwarded articles, auto-appended legal
disclaimers and webmail taglines. Attribution was performed at the **message
block** level, conservatively:

A block is attributed to **Epstein (certain)** only when at least one holds:
* the row lists Epstein (under any of his sender-name variants: "J",
  "J. Epstein", "jeffrey E.", "Jeffrey Epstein", ...) as the **sole** sender --
  the text before any quote marker is his outbound;
* the block carries his device signature `Sent from my BlackBerry 10
  smartphone.` (this specific form; the old-era `Sent from my BlackBerry(R)
  wireless handheld` line was used by correspondents too and is treated as
  non-decisive);
* a quote header (`From:` / `--- ... wrote:` / Russian-locale `пишет:` /
  mojibake variants) carries one of his two email addresses -- i.e. his own
  earlier message quoted back in a chain.

A block is attributed to **other correspondent (certain)** when it carries a
foreign mobile signature or appears below a quote header naming a foreign
address. The top-of-thread block of mixed rows (the message being replied to)
is *other (probable)* and excluded from statistics. Everything undecidable --
inner thread turns without signatures, conversation-paste blocks -- is
**ambiguous and excluded from all statistics**.

## 3. Cleaning and filtering

* Legal disclaimer boilerplate (two variants: "please note ..." and the
  `***`-wrapped "The information contained in this communication ..."),
  Yahoo! webmail taglines ("Do You Yahoo!? ...", "Food fight? ..." etc.) and
  device signature lines are stripped as **non-authored text**.
* Forwarded news articles (identified by article markers) and `>`-quoted
  pastes are excluded from prose statistics (25 blocks).
* URLs are removed from text before feature extraction; rows whose only
  content was a link (90 pure-Epstein rows) are counted as a
  structural pattern ("link-only message") but contribute no prose.
* Duplicate content (thread snapshots stored at multiple times, duplicated
  chain exports) is removed at block level by content fingerprint:
  6,394 duplicate blocks removed of 15,553 raw.

## 4. Usable corpora after filtering

| Corpus | Messages | Characters | Words |
|---|---|---|---|
| Epstein-authored (certain) | 2,222 | 535,975 | 95,248 |
| Same-archive correspondents (certain) | 4,020 | 2,275,786 | 381,576 |
| Ambiguous (excluded from all statistics) | 2,090 | - | - |

The comparison corpus (his correspondents) is the internal baseline used to
separate *distinctive* habits from generic email conventions: a habit that
his correspondents share is not treated as an Epstein marker even if it is
unusual relative to formal English.

## 5. Authorship uncertainty (documented)

* 2090 blocks (25.1% of attributed+ambiguous) could not be attributed and were excluded.
* The comparison corpus contains an unknowable minority of quoted-back
  Epstein text that carries no re-attributing evidence; this **dilutes**
  every reported contrast, i.e. effects are conservative.
* The old-era `BlackBerry(R)` signature is genuinely ambiguous (used by both
  sides); only the `BlackBerry 10 smartphone` form is treated as Epstein's.
* Sender-name variants were used to detect pure rows; any export row where
  the platform redacted (hatched blocks) sender emails both ways was only
  usable if a variant of his name was unambiguous.

Top recipients of his attributed mail are anonymised in this public version (`R01`–`R19` in the validation package); 19 matched correspondent pairs were used for the paired-length control.
export; rows addressed to his own address variants are grouped as
"notes to himself"):
[REDACTED] (210), (self - notes to himself) (158), [REDACTED] (130), [REDACTED] (91), [REDACTED] (83), [REDACTED] (51), [REDACTED] (41), [REDACTED] (29), [REDACTED] (28), [REDACTED] (23).

## 6. Reproducing this stage

```
[REDACTED — reproduction requires the separately held original archive and parser]
```
Input path is configured at the top of the script
[REDACTED — reproduction requires the separately held original archive and parser]
sandbox; adjust for your environment).
