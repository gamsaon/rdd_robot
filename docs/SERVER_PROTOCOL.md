# Delivery Server And Arduino/MSB Protocol

## Main Code

- Server + delivery state machine: `ros1_bot/bot_device/src/rddBot.py`
- RS232 Arduino/MSB test: `ros1_bot/bot_device/src/rs232_goal_test.py`
- Fixed goal test: `ros1_bot/bot_device/src/goal_test.py`

## TCP Server

`rddBot.py` opens a TCP server:

- IP: `192.168.10.40`
- Port: `40000`
- Robot name: `RDD`
- State publish interval: 500 ms

The robot periodically sends:

```text
RDD_<state>_<error>_<x_mm>_<y_mm>_<theta_deg>_
```

Example:

```text
RDD_1_0_0.00_0.00_0.00_
```

Meaning:

- `state=1`: ready
- `error=0`: no error
- position is in millimeters
- heading is in degrees

## State Values

| Value | Name | Meaning |
| ---: | --- | --- |
| 0 | none | no active state |
| 1 | ready | ready |
| 2 | move | moving or move request |
| 3 | load | load action |
| 4 | unload | unload action |
| 5 | initial | initial pose request |
| 9 | error | error state |

## Error Values

| Value | Name | Meaning |
| ---: | --- | --- |
| 0 | none | normal |
| 1 | ems | emergency stop |
| 2 | cannotMove | cannot move |
| 3 | cannotLoad | cannot load |
| 4 | cannotUnload | cannot unload |
| 9 | robot | robot error |

## Arduino/MSB RS232

Port:

```text
/dev/RS232_MSB_Comm
115200 baud
```

Robot to Arduino/MSB:

```text
[state: 1 byte]
```

Arduino/MSB to robot:

```text
[state: 1 byte][error: 1 byte]
```

Manual ready test:

```bash
python3 -c 'import serial; s=serial.Serial("/dev/RS232_MSB_Comm",115200,timeout=1); s.write(bytes([1])); r=s.read(2); print(list(r)); s.close()'
```

Expected success response:

```text
[1, 0]
```

## Known Issue To Review

In `rddBot.py`, the received TCP fields are currently parsed like this:

```python
currentDuty_RDD = int(parseMsg_tcpClient[1])
targetPoint.x = float(parseMsg_tcpClient[1])
targetPoint.y = float(parseMsg_tcpClient[2])
targetPoint.th = float(parseMsg_tcpClient[3])
```

`parseMsg_tcpClient[1]` is used both as duty/state and x position. Confirm the real server message format before enabling production delivery mode.
