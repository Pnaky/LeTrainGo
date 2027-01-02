# Changelog

## Website – 2027-01-02

- **New home page.** At the top two trains cross a viaduct and the phone next to them is the real app with simulated hubs, so anybody can try it without a train. The sky follows the time of day
- All the functions are on one page as tiles that lead to the articles, together with playing on more phones, DUPLO, the supported sets and the first start
- **The blog has the same look**, with a picture for every article
- Languages have their own panel in the header
- New video on the home page: all the important functions in two minutes

## 1.12.8 – 2027-01-02

- **The installed app takes the whole screen on Android.** The status bar and the phone's buttons, which were right under *Stop all*, are hidden, a swipe from the edge shows them. Chrome changes an app that is already installed by itself, when the app is closed and the phone is charging on Wi-Fi. To have it at once, remove the app and install it again. In the browser, on an iPhone and on a computer nothing changes
- **The icon of the app is in the header instead of its name**, so there is more room for how many trains move and how long the play lasts
- **Two fingers no longer zoom the app**, for example when two children drive at once. Whoever needs larger text can turn on *Force enable zoom* in the accessibility settings of Chrome
- The full screen has not been tried on a real phone yet

## 1.12.7 – 2027-01-01

- **Sent logs show the time**, not only the day, so that several logs from one day can be told apart
- **Sent logs can be deleted from the phone**, one by one or all at once. The author's copy stays until its 90 days are over, and the app says so before it deletes anything

## 1.12.6 – 2027-01-01

- **Trains start and brake with fewer commands**, about four a second instead of ten. On real trains 60337 the hub went silent only during gradual changes of speed, and never when the speed changed at once. The steps are a little bigger, the time from 0 to full speed is the same
- **A train that stopped answering returns in about seven seconds instead of half a minute** when the phone keeps its old connection. Logs from real trains showed that every further attempt held that connection, so the app now gives up the first one sooner and then only listens until the phone lets go
- The connection log also says how trains start and brake, also at every silent hub, and when you change it

## 1.12.5 – 2027-01-01

- **A train that stopped answering is back sooner** when the first attempt to connect it gets stuck. The app listens for its hub from the first moment, connects it as soon as the phone hears it, and gives up a stuck attempt after about three seconds instead of eight

## 1.12.4 – 2027-01-01

- **The lights of a train come on and go off smoothly.** When a train changes its speed or direction they still switch at once, and so does the light of a DUPLO train
- The battery level does not jump while driving. Under load it falls for a while, so the app takes it only from a train that has been standing for five seconds
- **A train made of two hubs has *Lights* in its menu**: lights by the direction of the ride and swapping the front and rear ones. Before, they were hidden under *Two hubs in one train*
- A group of settings you open moves up, so that all its rows are seen
- The new lights and battery reading have been tried only with simulated hubs

## Website – 2027-01-01, switches

- New article in English and Czech: how to throw LEGO switches from a phone with the box by Trixbrix, and how the idea from a forum got into the app in 18 hours

## 1.12.3 – 2027-01-01

- When a train that stopped answering does not connect again, the app says what to do: turn its hub off and on, then open the app again
- When you tap a hub in the list that is already connected, the app says so
- The connection log also has why connecting failed and how many times, whether the phone hears the lost hub, and the last commands before the hub went silent. The texts about data say so

## 1.12.2 – 2027-01-01

- The summary for development, sent only with consent, also counts how many switches were connected and how many times they were thrown. The texts about data say so

## 1.12.1 – 2027-01-01

- **Switches can wait in the depot.** Tap the pencil of a switch and then *To the depot*, or send all of them there at once. The phone lets the box go and the track stays as it lies. In the depot the switches have a part of their own under the trains, and when none is left on the main screen, their card disappears
- Switches by Trixbrix have been confirmed on a real box by a user, and so have two motors on one hub in the train 60198

## 1.12.0 – 2027-01-01

- **Trixbrix switches.** Connect the motorized box like a train and tap *Trixbrix switch* in the list of trains. Up to six switches are on one card under the trains, a tap on the picture throws them. Choose left or right, how the switch lies on the track and its color. *Stop all*, the child mode and the end of play leave the switches as they are. With more phones, only the one connected to the box controls it. The switches have not been tried in the app with a real box yet, so please write how they work
- **The connection log goes straight to the author.** When a train stops listening, tap *Settings → Help and version → Send connection log*. The app asks first and then shows a short number, which is all you need to mention. The log is deleted within 90 days. It can still be saved as a file
- **Sent logs** stay in the settings under their numbers for the same 90 days, so you can read exactly what was sent
- **Two coupled trains are drawn as one long train** with a locomotive at each end
- **What data the app sends** is described in one place on the website, and the settings lead there

## 1.11.6 – 2027-01-01

- **The tram from set 10308**, Holiday Main Street, has its picture and name. It needs the hub 88009 and the motor 88011
- On Android the phone sometimes hands the app its own question about the battery instead of the answer. The app skips it now, before it ended with an error

## 1.11.5 – 2027-01-01

- **A train that drops out again right after connecting is connected without your help.** The app keeps trying for about a minute. Until a stop reaches the train, the warning that it may be running stays
- While a train runs, the app no longer tries to reach trains that are turned off, so that the phone has time for the running one. A train you turn on still connects when the phone hears it, otherwise tap *Connect*. A train lost during the ride is looked for as before
- *Connect* cannot be tapped while the app itself is connecting the train
- The warning about a lost train does not return after you close it
- A train turned off in the app and on again within three seconds stays connected
- The connection log says which trains were turned off and which ones the app was looking for. When a hub stops answering, also whether it still sends anything and how the other trains answer, and it has warnings from the hub itself (low voltage, high current), the version of its program and which two hubs are one train

## 1.11.4 – 2027-01-01

- **Set 60536**, the High Speed Electric Passenger Train from 2027, has its picture and name
- The menu *Play* has icons

## 1.11.3 – 2026-12-31

- On an iPhone* the app says how to connect trains and leads to the steps, instead of saying that it cannot. * In Safari with the free beacio add-on

## Website – 2026-12-31, iPhone*

- An iPhone* connects trains too. * In Safari with beacio, a free add-on by another author that adds Bluetooth. The steps are under *Getting started*, and the website, the blog and the README say so everywhere

## 1.11.2 – 2026-12-31

- **A train that stops listening is back in about three seconds.** Sometimes a hub does not answer a command: the connection looked fine, the train ran on and *STOP* did nothing until Android gave up after 30 seconds. The app now connects again after 2.5 seconds without an answer and stops the train. Tried only with a simulated hub
- *Settings → Help and version → Send connection log*: when a train stopped listening or disconnected, the log says what came before. No names, and it goes only where you send it
- A train whose connection was lost before a stop reached it gets the warning that it may still be running
- The summary for development, sent only with consent, also counts hubs that stopped answering

## 1.11.1 – 2026-12-31

- **Two hubs in one train:** the front and rear lights can be swapped when editing the train. On some trains the rear ones shone while it went forward, and only the direction of the whole train could be changed

## 1.11.0 – 2026-12-31

- **DUPLO trains 10427 and 10428** from 2025: driving, the horn, the light in the color of the train and the volume. They read the tiles on the track by themselves and the app shows what the train does. The phone may ask to pair with the train first
- **Xbox controller** drives the trains, over Bluetooth or a cable. The triggers change the speed, buttons choose a train, stop it or stop all of them. More controllers can be used at once
- **Two hubs in one train:** two locomotives pull together with one control, and when one of them disconnects, the other one stops. The second hub can also have only lights
- **Lights by the direction:** a train with lights at both ends shines only at the front one, and they change when it goes the other way
- **Light mode**, or a mode that follows the phone. The dark one stays the default
- Settings, editing of a train and remote controls are in groups that open one at a time. *What is new* in the settings leads to the new features
- The app has its own dialogs instead of those of the browser. It asks before everything that removes or disconnects a train, a remote control or a phone
- A pencil at the picture of a train shows that a tap opens the editing
- The summary for development, sent only with consent, also counts the use of a game controller and of two locomotives, and stops of a DUPLO train by a tile
- The website, the guide about DUPLO and the README list the new trains and features

## Website – 2026-12-31, visits of the blog

- The blog counts visits with Google Analytics too, only with consent. It asks the same question as the home page and the choice is valid for both
- The footer of the blog has the part about privacy and cookies, where the choice can be changed

## Website – 2026-12-31, what the app counts

- New article in English and Czech: why the app asks to send a summary, what is in it, three days of numbers in two charts and what they cannot show

## 1.10.2 – 2026-12-31

- Connecting: a hub that does not answer is asked once more, and the app waits for it 6 seconds instead of 4
- When connecting fails, the app disconnects from the hub, so it does not stay taken without a card
- A hub turned off while connecting is told at once
- A hub without the expected Bluetooth service was taken for a closed list and the app said nothing, now it says that connecting failed
- The summary for development, sent only with consent, says more about problems: at which step connecting failed and with how many trains connected, commands that were not sent, settings that were not saved, and errors of the app as a kind and a line number, never their text. See *Problems* in docs/development.md

## Website – 2026-12-30, a more authentic DUPLO train

- The big-brick train on the home page and in the blog looks like a real toy: an engine moulded in one piece, a carriage and a tipper. It no longer has a face

## 1.10.1 – 2026-12-30

- Child mode: messages are shown under the lock. The advice to hold the lock used to cover it for eight seconds, so nobody could follow it at once

## Website – 2026-12-30, transparent icon

- The icon on the browser tab and in search results is the logo without the blue square. The icon of the installed app stays blue, it blends with the opening screen

## Website – 2026-12-30, how the app grew

- Six new articles in English and Czech: how the app grew version by version and how long each feature took, driving from several phones, the remote control 88010, a DUPLO train measured over Bluetooth, trains for small children, and eight trains with the depot
- Under an article there are the ones that follow it, so every article is linked from others
- All articles are under letraingo.app/blog/ or letraingo.app/cs/blog/, the old addresses lead there
- The language in the header of the blog is chosen in the same way as on the home page, and the home page keeps the choice

## Website – 2026-12-30, blog

- The guides and the article about how the app was made are together in a blog, letraingo.app/blog/ and in Czech letraingo.app/cs/blog/. All of them have the same header, picture and end, their addresses stay
- The article about how it was made is shorter. Its technical chapters are articles of their own: what to send to a train over Bluetooth and how to tell that a train is stuck

## Website – 2026-12-30, icon

- A square PNG icon instead of the SVG logo in the header of all pages, in a format and size that Google Search supports

## Website – 2026-12-29, DUPLO

- A guide in English and Czech about driving the DUPLO trains 10874 and 10875 from a phone, with the official app compared
- The title, the description and the heading of the home page mention DUPLO in all languages
- In the part about DUPLO both locomotives and their labels are in view from the start, and a label stays in view as long as its train does

## Website – 2026-12-29, video

- The home page shows a two-minute video of the app, in Czech on the Czech page and in English on the others. The YouTube player loads only after a click, the privacy text says so

## Website – 2026-12-29, depot

- The home page and the guide about several trains introduce the depot
- The first picture and the button under the demo look the same in all languages: the link to the news stays beside the button on a wide screen and below it on a narrow one
- The comparison in the guide about several trains mentions the sounds of DUPLO trains

## 1.10.0 – 2026-12-29

- **Depot:** the app remembers up to 40 more trains than fit on the main screen, each with its name, color, picture and direction. The house next to *Connect* on a train that is not connected opens the depot and lets you choose which train takes its place
- Connecting a train from the depot brings it back with everything the app knows about it. When the screen is full, a train that is not connected makes room for it. A connected train never leaves by itself
- A train from the depot whose color is taken gets another one until it returns
- The backup holds the trains in the depot too, and a phone that joined a game remembers more of its own trains
- Tested with a real train

## 1.9.0 – 2026-12-29

- **DUPLO trains 10874 and 10875** connect like any other train and drive together with Powered Up trains. The app plays their four sounds (horn, steam, departure and water) and switches the light. Tested on a real 10874, the set 10875 not yet
- **Action bricks:** the train reacts to all five of them. Yellow plays the horn, white switches the light, blue stops for water and leaves again, red stops the train and green turns it back
- The app notices when a DUPLO train stops by itself or somebody holds it
- A small mark on the control tells DUPLO trains from the others when both are connected
- The DUPLO trains from 2025 (10427, 10428) do not work with the app
- **Remote control 88010** connects to the app by its button at the top. The left buttons change the speed and stop the train, the right ones choose another train and stop all of them. Its light has the color of the train it drives, and the light of the chosen train blinks. Tested with a real remote
- Every phone in a common game can have its own remote. It drives the trains of that phone, also those connected to another one
- **Add a train from this phone:** a phone with Bluetooth that joined a game connects its own trains to it. They appear on the main phone and anybody can drive them. There may be eight trains in a game, so not all of them have to connect to one phone. Tested only with simulated hubs so far
- Trains connected to a phone that joined stop when that phone turns its screen off or does not hear from the main phone for ten seconds

## Website – 2026-12-29, other brands

- The home page recommends NoppenExpress to people with hubs of other brands

## 1.8.2 – 2026-12-29

- *Help with development* also counts how often phones play together and how many of them join. Only the phone with the trains sends it, only with consent and only as daily sums

## 1.8.1 – 2026-12-29

- *Help with development* also counts whether child mode and the end of play are used. The text under the question says so. Still only with consent and only as daily sums

## Website – 2026-12-28, stopping

- The train on the home page rolls to a stop after *Stop*, it no longer freezes at once. The app has not changed
- The passing express has only whole carriages

## 1.8.0 – 2026-12-28

- **Play together:** up to eight more phones or tablets join with a QR code or a six-digit number and drive the trains connected to the main phone. They need only the internet, not Bluetooth, so an iPhone or iPad can join too. It works on Wi-Fi and on mobile data
- Everybody who joins picks a brick character and takes one or more free trains. A train that belongs to somebody or is moving cannot be taken, only the main phone gives it to somebody else, and it can keep trains for itself
- **A child** has big buttons with three speeds. **An adult** has the usual control with the slider, lights and station stop, can stop all trains and allow driving again. The main phone decides who is an adult
- After *Stop all* the children wait until an adult allows driving again, a switch turns this off
- When a phone loses its connection, its trains go on and the main phone can stop them
- The website introduces the game and lists what is new in the last versions
- The names, pictures and speeds of the trains pass through a small server at Cloudflare that does not store them

## 1.7.0 – 2026-12-28

- New button *Play* in the header with the end of play, child mode and turning all trains off. It replaces the button that turned the trains off
- **End of play:** after 10, 20 or 30 minutes the trains stop smoothly and go to sleep until the next day. The time left is in the header and a note appears two minutes before. An adult adds five minutes by holding a button
- **Child mode:** big buttons and three speeds up to 60 %. Settings, editing and adding trains are locked, holding the lock opens them
- **Find the train:** a button in the window of the train blinks the light on its hub. A new train blinks by itself while you choose which one it is
- **Two motors** on one hub drive together. A short test finds out which way each of them turns. Tested only with simulated hubs so far
- The control on the website looks like the one in the app again

## 1.6.3 – 2026-12-28

- The guide says that the app runs in Chrome on phones, tablets and computers, not only on Android. A browser without Bluetooth shows where to open the page instead

## Website – 2026-12-28, eight trains

- The home page shows at first sight, in the features and in the specifications that up to eight trains is an experimental feature. The comparison in the guides and the article say it too
- The website says that the app runs in Chrome on phones, tablets and computers, not only on Android. iPhone and iPad still do not work

## 1.6.2 – 2026-12-28

- Trains stand in the middle of their picture, on tablets and in the large card on phones
- The countdown at a station stop is shown only once, on the button with the clock. The line under the name says *at the station*
- The question about *Help with development* in the guide says why it helps, and its buttons stay in view on small screens
- The website, the guides and the README say that up to eight trains is an experimental feature

## 1.6.1 – 2026-12-28

- The guide asks about *Help with development* too, until now the question came only after a longer ride. Nothing is chosen in advance
- After the first start the guide goes through all its pages. Opened later from the settings, it can be closed on every page, and *Automatic connection* in the settings opens only its own page instead of the rest of the guide

## 1.6.0 – 2026-12-28

- Five and more trains fit on one screen, on phones and tablets, and nothing scrolls. On a phone each train has a small card with its lights, station stop, ◀ ▶ and ■, a tap on the picture opens a large one with the slider
- New experimental switch for up to eight trains at once. How many connect depends on the phone
- The opening screen on Android 12 and newer no longer cuts the corners of the logo

## Website – 2026-12-28

- Two guides: how to control several trains at once and what to do when a train does not connect, in English and Czech
- The list of sets is in the page itself, so search engines read it without the script
- Titles say what the app is for in the words people search for

## 1.5.0 – 2026-12-28

- Animated ride: air flows around a moving train by its speed, sleepers run under it, and on a tablet a platform with a countdown arrives at a station stop. Can be switched off in the settings, off by itself where the system limits animations
- The station button shows the countdown
- Braking with the motor, added in 1.4.0, is now an experimental switch in the settings and is off by default. A stop lets the train roll out again
- The opening screen of the installed app is blue all over, no longer a blue square on black
- Holding a finger or tapping quickly no longer selects texts and pictures or opens a menu of the browser

## 1.4.0 – 2026-12-28

- A stop brakes the motor. Until now the train only rolled out
- Warning before the connection is lost: *weak signal* on the card and a message while the train runs. The app does not stop the train by itself
- When the connection is lost while a train runs, the app says how to stop it
- The name of a train can be saved in its hub, the list when connecting then shows it. On for new trains, off for trains already saved

## 1.3.1 – 2026-12-28

- *Check for updates* in the settings turns into *Update* when there is a new version. Until now the button to install it was hidden behind the settings

## 1.3.0 – 2026-12-28

- A new train asks which one it is right after connecting. The choice fills in its name and direction, the color is up to you
- Choosing 60509 Harbor Freight Train swaps forward and reverse, its motor is built in the other way round
- Shorter names of the trains, they fit on the card
- The Crocodile is drawn in line with the other trains
- Openings of the app are counted, only as daily sums by country, type of device and first or later opening
- New switch *Help with development*, off by default: after a play the app sends a summary without names, photos or train addresses. It asks after the first longer ride

## Website – 2026-12-27

- Every language has its own address, title and link preview, for example letraingo.app/cs/
- An article about how it was made: letraingo.app/story/ and in Czech letraingo.app/pribeh/
- Summary for AI assistants: letraingo.app/llms.txt
- Visits are counted with Google Analytics, only with consent. The app still measures nothing

## 1.2.0 – 2026-12-27

- Pictures for 60470 Arctic Polar Express, 60508 Police Train Heist and 10277 Crocodile and 60511 Vintage Steam Train
- All drawings are in one scale
- Other Powered Up motors: 88008, 88013, 88014, 88017, 88018, 45602, 45603, 45607
- German, Spanish, Portuguese, French, Polish and Hungarian
- Every language is one file in `translations`, anyone can add another one
- New logo and icon
- Set and part numbers link to the official LEGO pages
- New website with a train to drive right on the page and a list of supported sets and motors

## 1.1.0 – 2026-12-27

- New name and address: Le Train Go, letraingo.app/play/
- New logo and icon
- Website in Czech and English with its own 3D pictures
- Link to the website in the settings
- Backups from LeTrainGo 1.0.0 can still be loaded

## 1.0.0 – 2026-12-27

First public version.

- Drive up to six trains: speed, direction, immediate stop, station stop, lights
- Guide on the first start, also available in the settings
- Settings: language (Czech, English), top speed, button step, starting and braking, station stop time
- Order of trains by dragging or with arrows
- Pictures of trains in their own color, or your photo
- Backup for moving everything to another device
- The app looks for a new version by itself and updates when nobody is playing
- Automatic connection when Chrome remembers the trains
- Experimental stop when a train gets stuck
