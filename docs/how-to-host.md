# Host a game

Up to 12 phones, one Wi-Fi or one phone's hotspot, no internet and no account.

## Play

| Step | Who | What |
|---|---|---|
| 1 | Everyone | Join the same Wi-Fi. No Wi-Fi around? One phone turns on its hotspot and the others connect to it |
| 2 | Host | **Host game**. The lobby opens with the rules you used last |
| 3 | Friends | **Join game**, then tap the host's game in the list |
| 4 | Host | **Rules** to change the map, mode or time. **Balance** evens the teams |
| 5 | Host | **Start**. There is a countdown, and you can cancel in its first seconds |

After the match the host taps **Rematch** and everyone goes again. Friends can also join while a
match runs.

**Who should host?** The phone with the best connection, and on a hotspot the phone that shares
it: if that phone goes away, so does the network.

## When the host leaves

The match goes on. Another phone takes over within a few seconds, with the scores, the clock and
the teams as they were. Everyone sees who hosts now. If nobody can take over, the results so far
stay on screen.

A player who drops out gets their team and score back when they rejoin within 60 seconds.
A player who touches nothing for 50 seconds is warned, and removed at 70.

## If the game is not in the list

| Try | Why |
|---|---|
| Check that every phone is on the same Wi-Fi name | A guest network is a different network |
| Type the address the host's lobby shows, then **Join address** | Some routers block the search but let phones talk |
| Turn mobile data off while on a hotspot or a Wi-Fi without internet | Some phones move traffic to mobile data |
| Turn off a VPN | It can send the game's traffic elsewhere |
| Use one phone's hotspot instead | Hotel, school and café Wi-Fi often stops phones from reaching each other |
| Update the game on both phones | Different versions refuse each other and say which side is older |

The game uses UDP: ports 27620 to 27635 for play, the first free one, and 27640 to 27655 for the
search. Every phone in a game needs them, since any of them may host next.

## For developers: test it on one computer

```sh
tools/net/lan_match.py --copies 12 --loss 0.05 --delay 80 --host-goes dies --out out/lan
```

Starts twelve separate copies, each played by a bot, through a relay that loses and delays
packets. It checks that all play from start to rematch, that play is back within 5 s after the
host goes, that scores, clock and teams are kept, and that all agree on the final score.
`--host-goes leaves` or `stays`, `--apps 3` runs whole apps with their screens.

```sh
DISPLAY=:99 tools/android-lan.sh build/android/bni-debug.apk out/android-lan
```

An Android emulator joins a game hosted on this computer, by real taps, through to the rematch.

`tests/net/` holds the same rules as fast tests in virtual time.

## What only real phones on a real hotspot can prove

| Not proven yet | Why a computer cannot show it | What to try |
|---|---|---|
| Twelve phones on one phone's hotspot | Many phones cap a hotspot at 8 or 10 devices, and airtime is shared | Fill it up; note which phone shared it and how many got in |
| Finding games on real Wi-Fi | Routers and hotspots may drop broadcasts | Open **Join game** on each phone, count the seconds |
| Phones reaching each other, not only the host | Some networks allow only the way to the router, and then nobody can take over | Close the host's app mid-match |
| The hotspot's owner leaves | The network itself goes | The others should see the results so far |
| A host that locks the screen, or takes a call | Android stops the app; how soon differs per maker | Lock it mid-match; play should move on, and the phone should come back as a player |
| Wi-Fi power saving | The lock against it is taken (seen in the emulator), its effect needs a radio | Watch for toys moving in bursts, with the screen dim and the battery low |
| The host having no advantage | It needs hands and eyes | Swap hosts between two even players |
| Slow phones loading a map | The emulator is not a slow phone | Put the slowest phone in as host, then as joiner |
| Heat and battery of the host | It runs the match for everyone | Host for 30 minutes |
