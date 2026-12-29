# Android TV Cleaner for Home Assistant

Debloat apps and switch the home launcher on any real Android TV or Google TV device, straight
from your Home Assistant dashboard. No app to install on the TV, no special hardware -- just
Network (ADB) debugging turned on once in the TV's own Developer options.

## What it does

- **One switch per installed app.** Toggle it off to disable a junk/bloatware app (it stays
  installed, just hidden and stopped -- nothing is ever uninstalled), toggle it back on any time.
- **One button per launcher app.** Press it to make that app the TV's home screen -- the stock
  one, Google's own, or anything you've sideloaded yourself.
- **Diagnostic sensors** for the TV's model and which launcher is currently active.
- **Never touches core system packages.** A built-in safety list (the same one the open-source
  [cleanyourtv](https://github.com/Gathin23/cleanyourtv) project uses, refined across real
  reports from hundreds of real TV models) refuses to disable anything that could leave the TV
  unable to boot or reach the network -- this isn't optional or overridable.

## Setup

1. On the TV: Settings → Device Preferences → About → tap "Build" seven times to unlock
   Developer options, then Developer options → turn on **Network debugging** (sometimes called
   ADB debugging or Wireless debugging).
2. Find the TV's IP address (same screen, or your router's device list).
3. In Home Assistant: Settings → Devices & Services → Add Integration → search **Android TV
   Cleaner**.

   <img src="docs/screenshots/1-search.png" width="500" alt="Searching for Android TV Cleaner in Home Assistant's Add Integration dialog">

4. Fill in the TV's IP address (port defaults to 5555, the standard ADB port) and give it a name.

   <img src="docs/screenshots/2-setup-form.png" width="500" alt="The Android TV Cleaner setup form">
   <img src="docs/screenshots/3-filled-form.png" width="500" alt="The setup form filled in with a TV's IP address">

5. The first time you connect, the TV may show an on-screen prompt asking to trust this
   computer's ADB key -- accept it with the TV remote. Home Assistant will confirm the device
   and let you assign it to a room.

   <img src="docs/screenshots/4-name-and-assign.png" width="500" alt="Confirming the discovered device and assigning it to an area">

6. Done -- switches and buttons appear automatically for whatever's actually installed on your
   TV, no manual configuration needed.

   <img src="docs/screenshots/5-device-entities.png" width="500" alt="The resulting device page, with a toggle switch for every installed app and a button to set the home launcher">

## Is this safe?

Yes, with the caveat that any app toggle only ever *disables* (reversible any time), never
*uninstalls*, and the core-package safety list above is never bypassed. Network/ADB debugging
itself is the same feature Android's own developers intend for exactly this kind of control --
just turn it back off in Developer options if you'd rather not leave it on permanently.

## Optional: theme controls

Beyond debloating, you can also control what the TV's home screen actually *looks* like --
icon style, tile shape, font, and accent color -- right from Home Assistant. This piece only
works with one specific launcher, **[CleanMyTV Home](https://github.com/wingedpanther/cleanmytv)**
(a free, separate open-source project, not part of this integration). You have to install that
yourself first; this integration doesn't do it for you, and it's entirely optional -- skip this
whole section if you just want the debloat/launcher-switching features above.

### Installing CleanMyTV Home on the TV

Pick whichever is easiest for you:

- **Easiest: the desktop app.** Download [CleanMyTV](https://github.com/wingedpanther/cleanmytv/releases/latest)
  for Windows, Mac, or Linux, run it, point it at your TV's IP (same Network debugging you
  already turned on for this integration) -- it installs the launcher and sets it as home for
  you, no manual steps.
- **No desktop app handy: sideload the APK directly.** The same release page has a plain
  `CleanMyTV-Home-*.apk` file. Install it any way you'd sideload any Android app -- `adb install`
  from a computer, or a sideloading app on the TV itself (e.g. "Downloader"). You'll then need to
  set it as the TV's home screen yourself: this integration's own "Set home" button (shown
  further up) does exactly that once the app shows up in its switch list.

### Using the theme controls

Once CleanMyTV Home is installed and set as home, go back to the device page for your TV in
Home Assistant (Settings → Devices & Services → Android TV Cleaner → your TV) and reload the
integration (⋮ menu → Reload) so it picks up the new app. Four new controls appear automatically
in the Controls panel, right alongside the debloat switches:

<img src="docs/screenshots/6-theme-controls.png" width="500" alt="Accent color, Font, and Icon style controls shown alongside the app toggle switches">

- **Accent color** -- type any `#RRGGBB` hex color; the launcher recolors its focus highlight,
  icons, and clock to match, instantly.
- **Font** -- a dropdown: default, condensed, serif, or casual.
- **Icon style** -- a dropdown: banner (each app's own art), colour, mono (one flat color,
  tinted to your accent), or duo (two-tone).
- **Tile shape** -- a dropdown further down the same panel: wide, square, squircle, or round.

<img src="docs/screenshots/7-theme-controls-full.png" width="500" alt="Font, Icon style, and Tile shape dropdowns together">

Change any of them and the TV updates live within a second or two -- no reinstalling, no
restarting the launcher. Since these are just regular Home Assistant entities, you can also
drive them from automations or scripts -- for example, switching to a different accent color at
night, or on a schedule.

## Credits

The debloat safety logic is adapted, with credit, from
[cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT licensed) -- a desktop tool with the
same goal, covering hundreds of real TV models' own known-safe lists. This integration doesn't
depend on that project directly; it's a from-scratch Home Assistant integration that reuses the
same validated safety approach.

## License

MIT
