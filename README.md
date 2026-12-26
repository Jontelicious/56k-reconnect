# 56K Reconnect

[![56K Reconnect — The internet is calling](assets/social-preview.jpg)](https://jontelicious.github.io/56k-reconnect/)

> The internet is calling. Please don't pick up the landline.

**[Listen and download on the official website ↗](https://jontelicious.github.io/56k-reconnect/)** · [Get the complete sound pack](https://github.com/Jontelicious/56k-reconnect/releases/latest)

Five original, synthesized dial-up modem sounds for modern smartphones. Inspired by the whistles, chirps, dialing tones and static of the 56K era. No recorded modem samples, commercial sound effects or external audio assets are used. These are artistic recreations, not protocol-accurate modem signals.

## Download

| Sound | Length | Android | iPhone |
| --- | ---: | --- | --- |
| Classic Dial-Up | 24 s | [MP3](ringtones/android/56k-classic.mp3?raw=true) | [M4R](ringtones/iphone/56k-classic.m4r?raw=true) |
| Instant Handshake | 14 s | [MP3](ringtones/android/56k-instant.mp3?raw=true) | [M4R](ringtones/iphone/56k-instant.m4r?raw=true) |
| SMS Notification | 2.4 s | [MP3](ringtones/android/56k-sms.mp3?raw=true) | [M4R](ringtones/iphone/56k-sms.m4r?raw=true) |
| Connection Failed | 18 s | [MP3](ringtones/android/56k-failed.mp3?raw=true) | [M4R](ringtones/iphone/56k-failed.m4r?raw=true) |
| Hacker Edition | 29 s | [MP3](ringtones/android/56k-hacker.mp3?raw=true) | [M4R](ringtones/iphone/56k-hacker.m4r?raw=true) |

Classic includes dialing, ringback, answering tone and a full handshake. Instant skips dialing. SMS is a compact burst. Failed ends with a busy signal. Hacker adds original retro-terminal chirps and keyboard-like effects.

Use a comfortable playback volume; the tracks contain intentionally high-pitched tones.

## Install on your phone

**Android:** Download the MP3 and place it in the phone's `Ringtones/` folder (or `Notifications/` for the SMS sound). Select it under Settings → Sound & vibration. Menu labels vary by manufacturer.

**iPhone:** The M4R files are AAC audio in an MPEG-4 ringtone container, all under 30 seconds. A supported custom-tone import workflow is required; simply downloading an M4R does not install it. Alternatively, import the MP3 into GarageBand, export the project as a ringtone, and choose it in Settings → Sounds & Haptics. Menus and import support may vary by iOS version.

## Rebuild or remix

Requires Python 3, NumPy, SciPy and FFmpeg with MP3 and AAC encoders. On Fedora, install an FFmpeg build supporting both codecs if one is not already available.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generate.py
```

Use `python generate.py --output /path/to/output` to generate elsewhere. Fixed random seeds make the underlying synthetic audio reproducible in the same software environment; encoded bytes may vary with dependency and encoder versions. Output: mono, 44.1 kHz, nominal 128 kb/s, MP3 and AAC/M4R.

To verify the published audio files from the repository root:

```bash
sha256sum -c SHA256SUMS
```

## Licensing

The original generated sounds are offered under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The generator is offered under the [MIT License](LICENSE). No affiliation with any modem vendor or network provider.
