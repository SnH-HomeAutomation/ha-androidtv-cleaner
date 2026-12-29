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

## Optional: theme controls (if you also use CleanMyTV Home)

If the TV also has [CleanMyTV Home](https://github.com/wingedpanther/cleanmytv) installed as its
launcher (a free, separate open-source project -- debloats and gives the TV a cleaner home
screen), three extra dropdowns and a color field appear automatically: icon style, tile shape,
font, and accent color. These talk directly to that launcher's own settings, so changes apply
live -- no reinstalling anything.

This isn't a generic "reskin any launcher" feature; it only works with that specific launcher,
since the actual look is its own code. Nothing else changes if you don't have it installed --
you just won't see those extra controls.

## Credits

The debloat safety logic is adapted, with credit, from
[cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT licensed) -- a desktop tool with the
same goal, covering hundreds of real TV models' own known-safe lists. This integration doesn't
depend on that project directly; it's a from-scratch Home Assistant integration that reuses the
same validated safety approach.

## License

MIT
