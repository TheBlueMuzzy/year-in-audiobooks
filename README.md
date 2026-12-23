# Year in Audiobooks

A plugin for Claude that turns your audiobook history into a swipeable year-end recap.

![Sample cards](docs/preview.jpg)

*Sample data. Every book, author and narrator shown is invented.*

## What you get

- Hours, average book, longest streak and a listening calendar
- Your top narrators, and when in the day you listen
- How fast you got through each book, and which series you ran side by side
- Awards, an RPG class and a quest log of your unfinished series
- **The Struggle Bus**, for books you finished and still gave 1 or 2 stars
- Picks for next year, based on your ratings and not your hours

Cards with no data are left out.

## Install

**In the Claude app**

1. Open claude.ai/plugins
2. Choose Add, then Add marketplace
3. Paste https://github.com/TheBlueMuzzy/year-in-audiobooks
4. Add "Year in Audiobooks"

**In Claude Code**

```
claude plugin marketplace add TheBlueMuzzy/year-in-audiobooks
claude plugin install year-in-audiobooks@muzzy-audiobook-tools
```

## Use

Ask Claude: "Make my year in audiobooks." It asks which apps you use, tells you how to export your history, checks the list with you, then builds the page.

It has readers for Google Play Books, Audible, Libby and Goodreads exports. No export? Type a list of what you finished.

**Early version.** The Google and Audible readers were built from descriptions of those files and tested on made-up ones, not on real exports. If yours isn't read, Claude can usually map it by hand. Please open an issue with the column names, but not your data.

## Your data

The plugin has no server, account or tracking. Its scripts run in your Claude session and send nothing anywhere. Claude reads the files you attach, under your own Claude account's privacy settings, and may look up runtimes and recommendations by book title on the web. The page loads two fonts from Google Fonts.

The finished page shows what you listened to, when, and how you rated it. Think about that before you share it.

## License

MIT

Made by Muzzy, MuzzyMade@gmail.com
