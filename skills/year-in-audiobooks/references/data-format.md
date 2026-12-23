# Data format

## books.csv

One row per listen. A re-listen is its own row.

| Column | Needed | Meaning |
|---|---|---|
| title | yes | As sold, with subtitle if it helps tell books apart |
| short | no | Up to about 16 characters, for the book spine |
| author, narrator | no | One main narrator. For a full cast, use the name on the cover |
| series | no | Spell it the same way on every row |
| hours | for finished books | Runtime at 1x, as a decimal: 9 h 30 min is 9.5 |
| start | no | First real listen, YYYY-MM-DD. Blank if unknown |
| finish | for finished books | Last real listen, YYYY-MM-DD |
| status | yes | finished, dropped or in_progress |
| stars | no | The user's own rating, 0.5 to 5. Never a public average |
| published | no | Year first published |
| price | no | What they paid. Used only with --show-spend |

A book counts in the year it was finished. Dropped and in-progress books never count toward hours.

## listens.csv

`when,title`. `when` is local time, either 2026-01-31T20:15 or 2026-01-31. Extra columns are ignored. The calendar needs 14 days, and the time-of-day card needs 50 entries with times.

If one app logs daily listening and another doesn't, the calendar undercounts. Say so in `notes.calendar`.

## ratings.csv

`title,series,author,stars`, for every book they have ever rated. It feeds the stars card and lists series where every book got 5.

## owned.txt

One title per line: library, history, wishlist and earlier recommendations they turned down.
