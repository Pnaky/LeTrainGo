# Hub protocol, the part used here

The hub speaks the LEGO Wireless Protocol 3 over Bluetooth Low Energy. The full description is in the [official documentation](https://lego.github.io/lego-ble-wireless-protocol-docs/).

- Service `00001623-1212-efde-1623-785feabcd123`
- Characteristic `00001624-1212-efde-1623-785feabcd123`, used for writing and notifications

Every message starts with its length and a zero byte. Both are left out below.

## Sent

| Bytes | Meaning |
|---|---|
| `81 port 11 51 00 power` | Motor power, −100 to 100 as a signed byte, 0 = roll out, 127 = brake |
| `81 port 11 51 00 level` | Lights, 0 to 100 |
| `81 32 11 51 00 color` | Hub light, color index 0 to 10, 0 = off |
| `01 0d 05` | Ask for the MAC address |
| `01 06 02` | Subscribe to the battery level |
| `01 05 02` | Subscribe to the signal strength |
| `01 01 05` | Ask for the name of the hub |
| `01 01 01 …` | Save the name of the hub, at most 14 characters |
| `41 3b 00 03 00 00 00 01` | Report the current on every change of 3 units or more (last byte `00` = off) |
| `02 01` | Turn the hub off |

## Received

| Bytes | Meaning |
|---|---|
| `04 port 01 type type …` | Something was plugged in. Types used: 8 lights; motors 1 (45303), 2 (88011), 38 (88008), 46 (88013), 47 (88014), 48 (45603), 49 (45602), 65 (45607), 75 (88018), 76 (88017) |
| `04 port 00` | Something was unplugged |
| `01 0d 06 …` | MAC address, 6 bytes |
| `01 06 06 percent` | Battery level |
| `01 05 06 dBm` | Signal the hub hears, a signed byte, 0 = not known |
| `01 01 06 …` | Name of the hub |
| `02 30` | The hub is turning off, for example by its button |
| `45 3b low high` | Current: mA = value × 2444 / 4095 |

External ports are 0 and 1. Port `0x32` is the hub light, `0x3b` the current sensor.

With two motors the app sends the power to both ports, one message after the other. Which way each of them runs is found out by a person: the app moves them one by one and asks. The result (`flips`, by port) is saved with the train.

The browser allows only one write at a time per hub, so the app keeps a queue for each train.
