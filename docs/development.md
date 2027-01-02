# Development

## Files

| Path | Purpose |
|---|---|
| `site/play/index.html` | The whole app: styles, page, texts, code |
| `site/play/sw.js` | Service worker: server first, saved copy when offline |
| `site/play/manifest.json`, `site/play/icon.png`, `site/play/icon-round.png` | Home screen icon. The second one has a smaller logo that fits into the circle Android cuts out. Its blue is the same as `background_color`, so the opening screen is blue all over. The name under the icon is drawn by Android 11 and older, a page cannot switch it off |
| `site/favicon.ico`, `site/img/icon.png` | Icon for browser tabs and search engines: the logo in a transparent square. Google Search takes neither SVG nor a picture that is not square |
| `site/index.html`, `site/img`, `site/fonts` | The website, all languages in one page |
| `site/look.css`, `site/header.js` | What the home page and the blog share: fonts, colors, the header with the menu and the languages, tiles, the footer |
| `site/viaduct.js` | The scene with two trains at the top of the home page, see [The scene](#the-scene) |
| `tools/demo.py`, `tools/demo/` | Makes `site/demo/` (the app with simulated hubs for the phone on the home page) and `site/trains.js` (drawings and faces taken from the app). `tools/languages.py` runs it, neither is in the repository |
| `site/<language>/`, `site/sitemap.xml` | Made by `tools/languages.py`, not in the repository |
| `articles/` | Texts of the blog in English and Czech. Titles, dates and addresses are in `articles.json`, the keys are used by the tiles on the home page. `moved` marks those that used to be outside `/blog/`, a page at the old address leads to the new one |
| `tools/blog.py`, `site/blog/style.css`, `site/blog/ride.js` | Puts the header, the picture, the end and the links to other articles around the texts. `tools/languages.py` runs it, the finished pages are not in the repository. A new article also needs a picture in `site/img/tiles` and a row in `TILES`. `ride.js` moves the trains above the list of articles |
| `site/story` | Pictures for the blog |
| `site/llms.txt` | Summary of the project for AI assistants. Update it with the list of sets and add every new English article with a short description, tests check both. The sitemap needs nothing, it is made from `articles.json` |
| `site/robots.txt`, `site/google*.html` | For search engines. The second file proves the ownership in Google Search Console, keep it |
| `tools/drawings.py` | Generates the train drawings inside the app and the pictures of the sets in `site/img/sets` |
| `counter/` | Cloudflare Worker that counts how the app is used, see [Counting](#counting) |
| `together/` | Cloudflare Worker that passes messages when more phones play together, see [Playing together](#playing-together) |
| `site/join` | Leads to the app with the field for the number of a game |
| `tools/usage.py` | Shows the counted numbers |
| `translations/` | Texts of the app and the website, one file per language |
| `tools/languages.py` | Checks the texts and puts them into both pages |
| `tools/pictures/` | Scripts that make the pictures and the logo |
| `tests/` | Browser tests with simulated hubs |

The app is one file on purpose. An update is then a single upload, and a phone can never run a mix of an old and a new version.

## Run it

```
python tools/languages.py
python -m http.server 8000 --directory site
```

Open `http://localhost:8000/play/`. Bluetooth works on `localhost` without https. A phone needs https.

## Test it

```
pip install -r tests/requirements.txt
playwright install chromium
pytest tests
```

The tests of the counter and of playing together also need Node.js.

`tests/fake_hub.js` replaces Web Bluetooth with simulated hubs, so no train is needed. It reports which commands were sent, can turn hubs off and can "hold" a motor. It does not prove anything about a real hub: try driving, stopping and reconnecting on a train before a release.

## Release

1. Raise `VERSION` in `site/play/index.html` and the number in the badge of `README.md` and `README.cs.md`.
2. Add the changes to `CHANGELOG.md`. For a new minor version also put it on top of *What's new* on the home page (`nw1`–`nw3` in `translations/`), a test compares the number.
3. When `together/worker.mjs` changed, deploy it first, see [Playing together](#playing-together).
4. Push to `main`, or upload the `site` folder to your server.

Running apps read `VERSION` from the server when they open, when they return from the background and every 30 minutes. With no train connected they reload by themselves, otherwise they show an **Update** button, also in the settings. Without a higher number they do not notice the change until the next full start.

## Publishing

The workflow publishes the `site` folder with GitHub Pages: the website at `/`, the app at `/play/`. Before that it runs the tests in four parts at the same time: the website, the app, the kinds of trains with the depot, and playing together with the remote control. Nothing is published unless all of them pass. Add a new file with tests to one of the parts in `.github/workflows/test-and-publish.yml`.

1. *Settings → Pages → Source*: **GitHub Actions**.
2. For your own domain, enter it in *Settings → Pages → Custom domain*. Verify it first in the settings of your GitHub account.
3. At the domain registrar, add these DNS records (for `letraingo.app`, use your own account name in the last row):

| Type | Name | Value |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `pnaky.github.io` |

4. When the check passes, tick **Enforce HTTPS**. Bluetooth does not work without https.

Changing the address later means that everyone has to connect their trains again: browsers keep saved trains and Bluetooth permission per address.

## Pictures

The pictures and the logo are made by the scripts in [`tools/pictures`](../tools/pictures/README.md).

The list of supported sets is in the section `sets` of `site/index.html`, one row per set, the names are in `translations/` as `set_<number>`. A test checks that every listed set has a drawing in the app.

## The scene

The phone at the top of the home page is the real app: `tools/demo.py` takes `site/play/index.html` and adds simulated hubs, so the phone always looks and works like the current version. It is a page of its own in a frame, it counts nothing, sends nothing and saves nothing for the real app. `site/viaduct.js` reads the speed, the direction and the lights from it and moves the drawn trains.

The sun, the moon and the colors follow the clock of the visitor. `?h=17.5` in the address shows another hour, also in the blog. With reduced motion in the system the trains wait for a button.

The pictures are drawings: `land-*.webp` and `pines.webp` in `site/img`, the trains are the drawings from the app.

## Languages

The texts are in [`translations`](../translations), one file per language. `python tools/languages.py` checks them and puts them into `site/index.html` and `site/play/index.html`, so do not edit them there. See [Translating](translating.md).

Social networks and most search engines read a page without running its script. The tool therefore also makes a page for every language, for example `/cs/`, with its own title, description and link preview. The preview picture is `site/img/share.jpg`, made by `tools/pictures/share.py` from the home page.

## Measuring visits

The home page and the blog load the Google tag (`TAG` in `site/measure.js`) only after the visitor allows it. The choice is in `localStorage` as `web-consent` and can be changed in the footer. The event `open_app` counts taps on the Play button. Google Analytics is never loaded in the app. In a copy of the project set `TAG` to an empty text, the question then disappears.

The video on the home page is a picture with a link (`#watch`, `data-en` and `data-cs` hold the addresses). A click replaces it with the player from `youtube-nocookie.com`, until then the page loads nothing from YouTube. The pictures are `site/img/video-en.webp` and `video-cs.webp`.

## Counting

GitHub Pages shows no access logs, so the app sends short messages to a small Cloudflare Worker (`counter/worker.mjs`). It stores only sums per day in a D1 database: `day, what, detail, n`. The website, the domain and the delivery of the app do not depend on it: when the counter is off, the app works without counting.

**Openings, everybody.** At a start with internet the app sends `{"opened":"first"}`, or `"start"` when it already ran on that device (`vlaky-version` is saved). The Worker adds the country and the type of device from the request. Clearing the browser data makes a device new again. A reload and a start without internet are not counted, and some ad blockers may stop the message.

**Plays, only with consent.** When the page is hidden, the app sends one summary. Without internet or when the page is closing, it is saved and sent next time, it then counts for the day it arrives. The Worker takes only the values it knows (`summary` in `worker.mjs`), so a new counter has to be added in the app, in the Worker, in `tools/usage.py` and in the privacy texts (`prA` to `prE` of the website, the app leads to them by *What data the app sends*). The guide asks on its own page, and who did not answer there is asked after the first ride longer than 30 seconds, so people who never manage to connect a train are missing in these numbers.

The address of the counter is in `USAGE` in `site/play/index.html`. The app counts only on the address in `HOME`, the Worker accepts only messages from `APP`. A copy of the project counts nothing until both are changed. `site/play/index.html` opened straight from a disk shows the question in the guide and the switch in the settings only to look at, it counts and sends nothing.

### Set it up

The counter has to run before a version of the app that uses it is published. In `counter/`, with Node.js 22.19 or newer:

```
npx wrangler login
npx wrangler d1 create letraingo      # put the printed id into wrangler.toml
npx wrangler d1 execute letraingo --remote --file schema.sql
npx wrangler deploy                   # also after every change of worker.mjs
```

To stop counting, delete the Worker in the Cloudflare dashboard. The app does not notice.

### Read the numbers

```
python tools/usage.py 30
```

### Problems

What the counters of problems mean. They come only from plays with consent.

| Counter | Detail | Meaning |
|---|---|---|
| `connect failed` | `NetworkError` | Kind of the error. `NoAnswer`: connected, but the hub did not tell its address in 6 seconds. `HubGone`: it disconnected before that. `NotPaired`: it said nothing at all, as the DUPLO trains from 2025 do until the phone is paired with them (since 1.11.0). Up to 1.10.1 both are `Error` |
| `connect failed at` | `NetworkError link 3` | Kind, step and how many trains were already connected. Since 1.10.2 |
| `play with connect failed`, `play never connected` | | In how many plays it happened, and in how many of them no train was connected at all |
| `app error`, `play with app error` | `1.10.2 TypeError 1234` | Version, kind and line of `site/play/index.html` in that version, 0 = line unknown |
| `send failed` | `NetworkError` | A command did not reach a connected train |
| `hung`, `play with hung` | `3` | A connected hub did not answer a command in 2.5 seconds, and how many trains were connected. The app then connects again, which counts as `connect auto` |
| `save failed` | | The browser did not save the trains or the settings |

Steps of connecting: `choose` (the list of the browser), `link` (Bluetooth connection), `service` (the service of LEGO in the hub), `listen` (messages from the hub), `address`, `setup` (first commands).

The line of an error: `git log -S"VERSION = '1.10.2'" --oneline -- site/play/index.html` shows the commit of the version, `git show <commit>:site/play/index.html | sed -n 1234p` the line.

Failures of the automatic connection are not counted, the app keeps trying to reach hubs that are turned off.

`lost` also counts a train that was told to stop, but the stop did not reach it before the connection was lost. Up to 1.11.1 such a train was left out.

**Connection log.** *Settings → Help and version → Send connection log* sends what happened on that phone to the Worker, after a question. It is kept in the table `logs` for 90 days under a code of five characters, which the app shows. `python tools/usage.py logs` lists them and `python tools/usage.py K7F3A` prints one. *Save the log as a file* shares the same text. It holds: opening and hiding the app, connecting, disconnecting, slow answers (over 0.7 s) and hubs that did not answer, with the signal, the battery and the type of the phone. No names or addresses of trains. When a train stopped listening, look at the rows before `NO ANSWER`: a weak signal and slow answers point to the range or interference, a good signal and quick answers to the hub, and only one of more trains to that hub or its batteries. Since 1.11.5 `NO ANSWER` also says:

- *messages from the hub 3 since then*: the hub still talks, so only the command got stuck. With 0 and many before, the whole connection went silent. A standing hub says little, compare it with *before*
- *train 2 spoke / answered*: when the others went silent too, it is the phone
- *low voltage*, *high current*, *too much power*: the hub warned of it during this connection, each warning also has its own row `hub says`, as has an error the hub returned
- which trains the app was looking for

In other rows `turned off` is a hub turned off by its button or by the app, and `not back` a train that did not connect in 15 seconds.

Since 1.12.3 the log also says how connecting went, because a hub that blinks and does not connect is a matter of the phone:

- *tried 21x: NetworkError Connection attempt failed., link, 12-40 ms*: how many attempts ended the same way, the error, the step and how long they took. Many in tens of ms = the phone refuses at once. About 8000 ms = the app gave up waiting. *waited for train 3* = the app was just connecting another train
- `heard`: the phone hears the hub again, with the signal. *not heard* at a hub that blinks = the phone does not listen. `still lost` has the same numbers when the app is hidden
- since 1.12.5 the app listens for the hub during the return too, so `heard` comes before `back`. An attempt that ends at the step `service` was stuck on the old connection. In the logs from real trains the hub was heard 4.1 seconds after the last such attempt, so since 1.12.6 it is cancelled after 2.5 seconds and the app then only listens for up to 6 seconds
- `start and braking`, also in `NO ANSWER`: percent of power a second, `at once` = a single command for every change
- `before it`: the last 8 commands before `NO ANSWER`, when they were sent and how long the answers took
- `chosen in the list`: another hub than the wanted one was tapped, perhaps one that was already connected
- `joined` and `split`: two locomotives in one train

## Switches on the track

A box by Trixbrix that throws a switch connects like a LEGO hub with a motor on port A. A person says that it is a switch in the list of trains (*Trixbrix switch*), then it moves from `trains` to `points`. What drives or stops trains works only with `trains`, so it never reaches a switch.

A tap sends the power 100 or -100 at once, one is straight and the other the branch. On a real box a stop does not move the switch, so the app never sends it. The box does not say how the switch lies: after connecting the app shows no position until the first tap, which sets it straight.

Switches in the depot are in `rested`. They have no tile and are not in `devices()`, so the app does not look for their boxes. On the way to the depot the box is disconnected and nothing is sent to it, so the track stays as it lies. Choosing the box in the list of Chrome brings the switch back.

## Playing together

A hub accepts one connection, so one phone keeps all the trains and the others tell it what they want. They run the same page as `/play/#<number>`. Their trains have `remote: true` and the usual cards, only `go`, `halt`, `station` and `setLight` send a wish instead of a command. The phone with the trains checks every wish (`fromGuest`): only an owner drives a train, only a free one can be taken, and only it decides who is an adult.

The messages pass through a Worker (`together/worker.mjs`) with one Durable Object per game. It does not read them. It keeps a random key of the game and the marks of removed phones, and forgets both when the game ends, two hours after the phone with the trains left at the latest. A child without a connection leaves its trains running, a phone with the trains that lost the internet still drives them over Bluetooth.

The address of the Worker is in `TOGETHER` in `site/play/index.html`. The Worker accepts only pages from `APP`, in a copy of the project change both.

### Trains on the phone of a guest

A guest with Bluetooth can connect its own trains (`held`). They have no card there. The guest describes each of them in one message, `bring`, after every change, and the main phone keeps a picture of it in `trains` with `remote: true` and `from`. Whoever drives such a train asks the main phone, and that sends an `order` to the phone that holds the train. So the rules are still checked in one place and the Worker does not know about it.

Nobody else can stop these trains, therefore the phone that holds them stops them by itself when its screen goes off, when the connection is lost, or when it hears nothing from the main phone for ten seconds (`watchHeld`, the main phone sends `beat` every five). *Stop* pressed on the phone that holds the train does not wait for the answer.

### Set it up

The Worker has to run before a version of the app that uses it is published. In `together/`:

```
npx wrangler login
npx wrangler deploy                   # also after every change of worker.mjs
```

The free plan is enough. Over its daily limit Cloudflare refuses connections until midnight UTC and charges nothing. The limit is shared with the counter.

To try a version on phones before a release, deploy the Worker with `[assets]` that hold a copy of the app and with `APP` set to its own address, then deploy it again without them.

## Remote control 88010

It connects like a train and `pair()` finds out what it is. `pad` is not in `trains`, `pad.drives` is the train it drives. The buttons call the same functions as the buttons on the screen (`press`), so on a phone that joined they ask the main phone. It takes one of the Bluetooth connections of the phone.

## Add a train drawing

1. In `tools/drawings.py` write a function that draws the train and add a row to `SETS` with the middle of the locomotive and of the whole train (a test checks it). Draw the type of train in a simple way, do not copy the look of a real product.
2. Find the motor in the building instructions. If its cable points to the wagons, or the remote drives the train forward with the minus button, add the number to `REVERSED`. Choosing the train in the app then also sets *Swap forward and reverse*.
3. Run `python tools/drawings.py`.
4. Add its name, at most 10 letters so that it fits on the card, as `set_<id>` to `app` in `translations/en.json` (other languages can follow) and run `python tools/languages.py`.

Never rename an existing `id`, browsers have it saved.

## Saved data

Everything is in `localStorage` of the page's origin:

| Key | Content |
|---|---|
| `vlaky` | Trains in their order. A train is identified by the MAC address of its hub |
| `vlaky-depo` | Trains in the depot, the same format. They are remembered, but have no card and do not connect by themselves |
| `vlaky-vyhybky` | Switches, the same format with `track`. Those with `away` are in the depot |
| `vlaky-foto-<mac>` | Photo of a train |
| `vlaky-settings` | Settings |
| `vlaky-guide`, `vlaky-version` | Guide already seen, last version that ran |
| `vlaky-end` | When the play ends and how long it was set to |
| `vlaky-game` | The game on more phones that runs here: number, key, people and their trains |
| `vlaky-pad` | The remote control 88010 that may connect by itself |
| `vlaky-joined` | The game this phone joined and what it proves itself with |
| `vlaky-help` | `yes` or `no` to helping with development, missing = not asked yet |
| `vlaky-unsent` | Summaries waiting to be sent, at most 50 |
| `vlaky-diary` | What happened to the connections, the last 400 rows. It leaves the phone only when somebody sends it |
| `vlaky-sent` | The logs sent from this phone with their codes, at most 20 and for 90 days, to be read or deleted under *Sent logs* |

## How stopping works

- Speed changes go out in steps every 50 ms. Only the latest target speed counts, older ones are never queued.
- A stop skips the steps and is sent as the next command. The motor is switched off and the train rolls out. With the experimental *Brake with the motor* it brakes, after a second the wheels turn freely again.
- When the page is hidden, every train is stopped. Android may pause a hidden page, so it could not stop them later.
- If the connection is lost while a train runs, the app can no longer stop it. Use the button on the hub.
- Every command waits for the answer to the previous one. When a hub does not answer, the connection still looks fine and the train runs on, but nothing can be sent, not even a stop. Android ends such a connection only after 30 seconds (`GATT_WAIT_FOR_RSP_TIMEOUT_MS` in [gatt_int.h](https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/heads/main/system/stack/gatt/gatt_int.h)). The app waits `HUNG` = 2.5 seconds, then disconnects, connects again and stops the train (`hang`, `comeBack`). **Why a hub does not answer is not known, and this was tried only with a simulated one.**

## How many trains

A hub talks to one phone at a time, the limit is on the side of the phone. Android 13 and older hold seven Bluetooth LE connections, new versions promise at least eight (`GATT_MAX_PHY_CHANNEL` and `GATT_MAX_PHY_CHANNEL_FLOOR` in [bt_target.h](https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/heads/main/system/internal_include/bt_target.h)), and a watch may take one of them. So six trains are the usual limit and *Up to 8 trains* is an experimental switch. Eight is also the number of colors, each train has its own. Nobody has tried more than one real train yet.

All trains always fit on one screen. `#app` has the class `many` with five and more trains and `more` with seven and more. On a phone these are small cards made of the same elements, `enlarge()` opens one of them. The button that stops all trains is never covered.

## Weak signal

The hub reports how strong it hears the phone. Under `SIGNAL.weak` (−88 dBm) the card says *weak signal*, over `SIGNAL.good` (−82 dBm) the warning ends. **Both numbers are an estimate, nobody has measured them on a train yet.** To measure: switch on *Stop when stuck*, drive away until the connection is lost, then tap *Send log* and read the column `signal dBm`.

## Stop when stuck

A held motor draws more current. The app learns the usual current for each speed while driving and stops the train after 0.8 s above `usual + 0.035 × speed²` mA. Measured with one set (60337, battery 94 %, lights off):

| Speed | Free | Held |
|---|---|---|
| 10 % | 63 mA | 63 mA |
| 20 % | 69 mA | 87 mA |
| 30 % | 81 mA | 131 mA |
| 40 % | 87 mA | 193 mA |

Below 20 % the difference cannot be measured, so slow trains are not watched. Curves and heavy trains are not covered by these numbers, which is why the function is off by default. Logs from other trains are welcome.
