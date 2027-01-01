# Hub protocol, the part used here

The hub speaks the LEGO Wireless Protocol 3 over Bluetooth Low Energy. The full description is in the [official documentation](https://lego.github.io/lego-ble-wireless-protocol-docs/).

- Service `00001623-1212-efde-1623-785feabcd123`
- Characteristic `00001624-1212-efde-1623-785feabcd123`, used for writing and notifications

Every message starts with its length and a zero byte. Both are left out below.

## Sent

| Bytes | Meaning |
|---|---|
| `81 port 11 51 00 power` | Motor power, −100 to 100 as a signed byte, 0 = roll out, 127 = brake |
| `81 port 11 51 00 level` | Lights, 0 to 100. The app fades them itself, one message every 50 ms |
| `81 32 11 51 00 color` | Hub light, color index 0 to 10, 0 = off |
| `01 0d 05` | Ask for the MAC address |
| `01 06 02` | Subscribe to the battery level |
| `01 05 02` | Subscribe to the signal strength |
| `01 01 05` | Ask for the name of the hub |
| `01 01 01 …` | Save the name of the hub, at most 14 characters |
| `41 3b 00 03 00 00 00 01` | Report the current on every change of 3 units or more (last byte `00` = off) |
| `02 01` | Turn the hub off |
| `01 0b 05` | Ask what kind of device it is |

## Received

| Bytes | Meaning |
|---|---|
| `04 port 01 type type …` | Something was plugged in. Types used: 8 lights; motors 1 (45303), 2 (88011), 38 (88008), 46 (88013), 47 (88014), 48 (45603), 49 (45602), 65 (45607), 75 (88018), 76 (88017) |
| `04 port 00` | Something was unplugged |
| `01 0d 06 …` | MAC address, 6 bytes |
| `01 06 06 percent` | Battery level. It falls under load, so the app shows only the level of a train that has been standing for 5 seconds |
| `01 05 06 dBm` | Signal the hub hears, a signed byte, 0 = not known |
| `01 01 06 …` | Name of the hub |
| `01 0b 06 type` | Kind of device, `42` = remote control 88010 |
| `02 30` | The hub is turning off, for example by its button |
| `45 3b low high` | Current: mA = value × 2444 / 4095 |

External ports are 0 and 1. Port `0x32` is the hub light, `0x3b` the current sensor.

With two motors the app sends the power to both ports, one message after the other. Which way each of them runs is found out by a person: the app moves them one by one and asks. The result (`flips`, by port) is saved with the train.

## Remote control 88010

It has the same service and messages as a hub and calls itself *Handset* in the list of devices. The bytes come from the source code of [node-poweredup](https://github.com/nathankellenicki/node-poweredup). A real remote works with this app.

| Bytes | Meaning |
|---|---|
| `04 port 01 37 00 …` | Received: buttons, port 0 on the left and 1 on the right |
| `41 port 00 01 00 00 00 01` | Sent: report the buttons |
| `45 port value` | Received: `01` plus, `ff` minus, `7f` red, `00` released |
| `41 34 00 01 00 00 00 00`, then `81 34 11 51 00 color` | Sent: color of its light, the same index as on a hub |

A remote that is on also looks for hubs by itself. Connect the trains first, a hub that is connected does not answer it.

## Queue

The browser allows only one write at a time per hub, so the app keeps a queue for each train.

## DUPLO trains

Sets 10874 and 10875 (2018) speak the same protocol and have everything built in. The bytes below come from the source code of [legoino](https://github.com/corneliusmunz/legoino), [node-poweredup](https://github.com/nathankellenicki/node-poweredup) and [duplo-train](https://github.com/wotzlaff/duplo-train). A real train 10874 with firmware 1.6 accepted the commands for the motor, light and sounds 5, 7, 9 and 10.

| Port | Type | Part |
|---|---|---|
| `00` | 41 | Motor, the same command as above. `127` is never sent, its effect on this motor is not known. |
| `01` | 42 | Speaker |
| `11` | 23 | Light in front, color index 0 to 10 |
| `12` | 43 | Color sensor under the train |
| `13` | 44 | Speedometer |
| `14` | 20 | Voltage, not used |

| Bytes | Meaning |
|---|---|
| `41 01 01 01 00 00 00 01`, then `81 01 11 51 01 sound` | Play a sound: 3 brakes, 5 departure, 7 water, 9 horn, 10 steam |
| `41 13 00 01 00 00 00 01` | Report the speed of the wheels, `45 13 low high`, signed |
| `41 12 01 01 00 00 00 01` | Report the colored bricks on the track, `45 12 color`: 3 blue, 5 green, 7 yellow, 9 red, 10 white, `ff` none |
| `41 11 00 01 00 00 00 00`, then `81 11 11 51 00 color` | Light |

- A train is recognized as DUPLO by these types (the light only on port `11`, the remote control 88010 has the same type on `34`), and the ports are taken from the messages `04`.
- That train told its MAC address, before the messages `04` about its parts, so the app waits for them. If a train does not tell the address, the app uses the id the browser gave to the device.
- It also reports the signal, its name (Train Base) and the battery. The battery falls under load (99 % standing, 87 % at full speed, then 99 % again), so the app shows only the value of a standing train.
- The train may stop by itself and sends no message about it. The app sees it by the speedometer and stops too.
- Below a power of about 25 the train does not move, and above 60 it gets only a little faster. The wheels reported 130 at power 33, 161 at 40, 195 at 48, 237 at 63, 255 at 85 and 272 at 100. The app has a table (`DUPLO_POWER`) that makes every step on the slider add the same speed.
- While the app is connected, the train does nothing on the colored bricks by itself. The app plays the horn on yellow, stops for three seconds and plays the water on blue, switches the light on white, stops on red and turns back on green. The colors and their mode come from [sharpbrick/powered-up](https://github.com/sharpbrick/powered-up). A real train reported each color once for every pass over a brick.
- One sound cuts off another ([duplo-train](https://github.com/wotzlaff/duplo-train) says it too), so the train leaves the water without the departure sound. Sound 7 lasts about a second. It seems that the train also ends a sound soon after its wheels stop, therefore the app brakes 0.3 s after the water began.
- One author saw the train miss a command from time to time, so the app sends the last speed three times.

### Trains from 2025

Sets 10427 and 10428 have other parts on other ports. The bytes come from [ha-duplo-train](https://github.com/KostaMadorsky/ha-duplo-train), [my-10427](https://github.com/Arrowana/my-10427) and [RailJoy](https://github.com/hornad-studio/railjoy).

| Port | Type | Part |
|---|---|---|
| `32` | 41 | Motor. A City hub has its light on this port, so the app sends no colors there |
| `34` | 90 | One part for the light, the horn and orders to drive |
| `36` | 44 | Speedometer |

| Bytes | Meaning |
|---|---|
| `81 32 11 51 00 power` | Power of the motor |
| `81 34 11 51 01 order 01 power 00` | Order to drive: 1 forward, 2 back, 3 stop |
| `81 34 11 51 01 04 01 color 00` | Light: 1 white, 7 green, 8 yellow, 9 light blue, 10 purple, 11 light pink, 12 red, 15 dark blue, 0 off. There is no orange, the app sends yellow |
| `81 34 11 51 01 07 01 00 00` | Horn |
| `41 34 01 01 00 00 00 01` | Report what the train does, `45 34 01 a0` and 100 + power |
| `01 12 05`, `01 12 01 volume` | Ask for the volume and set it, 0 to 100 % |

- The train says nothing until the phone is paired with it. A page cannot ask for pairing, but reading or writing makes the phone offer it, so the app keeps asking for a while.
- The projects do not agree on which of the two commands moves the train. The app sends the power, and when the train does not confirm the direction in 0.9 s, it tries the order and then both. A stop goes both ways until one of them is confirmed.
- The app sends at most five speeds a second, a stop at once. More of them block the connection.
- The train reads the tiles on the track by itself and the app only follows what its motor does.
