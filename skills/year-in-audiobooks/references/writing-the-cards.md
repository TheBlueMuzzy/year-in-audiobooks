# Writing the cards

Copy goes in `words.json`. Speak to the user as "you". Short, specific, a little playful. Tease the year, never the person.

## Fields

| Field | Shape | Use |
|---|---|---|
| name | text | On the cover. Leave out to say "You finished" |
| title | text | If their year were a book, its title. Mix two things they really listened to |
| headlines | card: text | Replaces a card's default headline |
| notes | card: text | One or two sentences under a card |
| awards | book, line | 4 to 8 |
| class | name, line | An RPG class that fits how they listen |
| taste | head, text | 4 to 6. End with a "Hard no" |
| quests | series, done, started, total, note | Series they have begun |
| picks | title, by, why | 3 to 6 |
| method | list of text | Every gap, guess and exclusion |

Card names: cover, hours, calendar, narrators, timeline, clock, pace, awards, class, struggle, stars, taste, quests, picks, end.

## Headlines

State the finding, not the topic. "In September, you listened every single day" beats "Your calendar". The defaults are plain and correct, so replace one only when the facts hold something better.

## Awards

`award_ideas` in `facts.json` has longest, shortest, fastest, most days and oldest. Add ones only this person could win: bought twice, waited longest on the shelf, finished in one sitting. Give each a name and the number that earned it.

## Struggle Bus

Appears by itself when a finished book has 1 or 2 stars. If the user disliked a book but gave no star, ask for one. Don't assign it. Use their own reason in the note.

## Taste

Build it from stars and stated reasons, and say which. Look at what the 5s share and the 1s to 3s don't: how the lead behaves, how the world works, how the plot turns, tone, narration. "Clever magic systems" is a pattern. "Fantasy" is not. If a claim has a counterexample in the ratings, drop it or name the exception.

With fewer than about 10 ratings, say the read is a first guess.

## Quests

Look up how many books each series has now. Count an unfinished book as started, not done.

## Picks

- Search before choosing. Confirm that the book exists, has an audiobook, and who reads it and for how long.
- Check each against the hard nos, by reading what critical reviews complain about.
- `by` holds the author, narrator and hours. `why` names a book of theirs and the shared trait.
- Prefer a series opener or a standalone. Say how many books they would be signing up for.
- Vary them: one safe, one stretch, one short.
- If the user has already turned one down, don't bring it back.
