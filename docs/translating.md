# Translating

Every language is one file in [`translations`](../translations). It holds the texts of the app and of the website. You do not need to install or program anything.

| File | Language |
|---|---|
| `en.json` | English, the source |
| `cs.json` | Czech |
| `de.json` | German |
| `es.json` | Spanish |
| `fr.json` | French |
| `hu.json` | Hungarian |
| `pl.json` | Polish |
| `pt.json` | Portuguese (Brazil) |

## Add a language on GitHub

1. Open [`translations/en.json`](../translations/en.json) and copy its content.
2. In the folder `translations` choose *Add file → Create new file*. Name it with the [two-letter code](https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes) of the language, for example `it.json`, and paste the content.
3. Change `"language": "English"` to the name of the language in that language, for example `"Italiano"`.
4. Translate the texts on the right side. Leave the names on the left side as they are.
5. Choose *Commit changes* and *Propose changes*. GitHub creates a pull request and the texts are checked automatically.

The language then appears by itself in the app, on the website and in the menus.

## Fix a text

Open the file of the language, click the pencil, change the text and propose the change.

## Good to know

- Keep `{n}`, `{name}` and other words in curly brackets, the app replaces them. You can move them within the sentence.
- Keep `<b>` and `</b>` around the words that should be bold.
- `colors` and `icons` are lists, keep the number and the order of the words.
- `title` and `desc` are shown in search results and in link previews. Keep `title` under 60 and `desc` under about 170 characters.
- Leave a text empty (`""`) if you are not sure. English is shown instead.
- Short texts are on buttons, keep them short too: `add`, `stopAll`, `connect`, `atStation`, `stopping`, `lead`, `open`, `dAll`.
- *Enabled* and *Relaunch* stay in English, Chrome shows them that way. For *Add to Home screen* use the words from Chrome in your language.
- The names 88009, Powered Up, Bluetooth, Chrome and Le Train Go do not change.

## With Python

```
python tools/languages.py --new it Italiano   # prepares translations/it.json
python tools/languages.py                     # checks all files and puts them into both pages
```
