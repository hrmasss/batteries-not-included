# The free build

The whole game from this repository, as an Android app. It is free, and stays free.

| | |
|---|---|
| **In it** | Games over your own Wi-Fi or a hotspot for up to 12, bootcamp with bots, seven lessons, three maps, seven guns and the frag, six toys with six looks each |
| **Not in it** | Ads, tracking, accounts, purchases. It never needs the internet |
| **Phones** | Android 10 or newer, 64-bit ARM |
| **Size** | About 59 MB |
| **Version** | Settings > About. Phones with different versions refuse each other and say which one to update |

## Get it

There is no public release yet. When there is one it will be on the repository's Releases page, with its SHA-256.
Until then, build it yourself.

1. Copy the `.apk` to the phone and open it.
2. Android asks once whether that app may install others. Allow it.
3. Open the game. It offers the lessons; you can skip them.

A build from here and one from somewhere else are signed by different people. Android will not put one over the
other: remove the old one first. That also removes its settings.

## What it may do on your phone

| Permission | Why |
|---|---|
| Internet, network state, Wi-Fi state, multicast | Finding and playing games on your own network |
| Keep awake | So the Wi-Fi does not nap mid-match |
| Vibrate | Short shakes. Settings > Controls turns them off |

None of them asks you anything, and nothing leaves your network.

## Build it

```sh
tools/build-android.sh debug          # quick: stock engine, phones and emulator, about 200 MB
```

The small one:

```sh
tools/build-engine.sh                 # once: the engine without 3D, Vulkan and XR (36 MB instead of 71)
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=~/my.keystore GODOT_ANDROID_KEYSTORE_RELEASE_USER=me GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=...
tools/build-android.sh release        # build/android/bni-release.apk
```

What the tools need is in [android.md](android.md).

## Licences

Code: GPL-3.0-or-later. Art, sound and maps: CC BY-SA 4.0. Letters: Lilita One, SIL Open Font License. Engine:
Godot, MIT. The app shows every licence in full under Settings > About.

You may share the app, change it and share that too. If you do, pass on the source and keep the same licences.
