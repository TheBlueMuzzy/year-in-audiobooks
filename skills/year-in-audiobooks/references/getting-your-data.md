# Getting the data

Give the user only the section for their app. Menu names change, so if a label isn't there, look up the current steps instead of guessing.

## Google Play Books

1. Open takeout.google.com, signed in to the account they listen with.
2. Choose "Deselect all", then tick only "My Activity".
3. In the My Activity options, set the format to JSON, and limit the activity data to Google Play Books.
4. Create the export, then attach the zip here.

What it has: a line for each logged listen, with title and time. What it lacks: runtime, narrator, star ratings and wishlist. If activity saving was off, it will be empty.

**Not yet confirmed against a real export.** The reader looks for entries that start with "Listened to". If it reports none, open the file and see how listens are worded. If there are none at all, fall back to a typed list.

The user's own stars are on each book's page in the Play store, under "My reviews". The large number near the top is the public average, not theirs.

## Audible

1. Open amazon.com/hz/privacy-central/data-requests/preview.html, signed in. Outside the US, use the local Amazon address.
2. Choose Audible, submit the request, and confirm the email Amazon sends.
3. When the zip arrives, usually after a day or more, attach it here.

What it has: one row per listening session, with length, and a library file. Amazon doesn't document its column names, so the reader matches them loosely. **Not yet confirmed against a real export.** Check the reader's line saying which columns it used.

Quicker, without the calendar: the user copies their finished titles from the Audible library page.

## Libby

1. Tap Shelf, then Timeline.
2. Filter to the year if wanted. Filters carry into the export.
3. Tap Actions, then Export Timeline, and choose the spreadsheet.

These are borrow and return dates, not listening dates. Never build a calendar or pace card from them. Ask which loans were finished.

## Goodreads

On the website: My Books, then Import and export, then Export Library. The CSV has stars and a read date, and mixes print with audio. Ask which were audiobooks.

## Anything else

A typed list works: title, roughly when they finished, stars. Month-level dates are fine for finish (use the last day of the month and say so in `method`), but leave start blank so no pace is claimed.

## Reading their account in a browser

Only if the user asks, and only in a browser where they are already signed in. Read their own library, history and order pages one at a time. Change nothing, and accept no prompts on their behalf.
