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
3. In Home Assistant: Settings → Devices & Services → Add Integration → **Android TV Cleaner** →
   enter the IP.
4. The first time you connect, the TV may show an on-screen prompt asking to trust this
   computer's ADB key -- accept it with the TV remote.

That's it -- switches and buttons appear automatically for whatever's actually installed on your
TV, no manual configuration needed.

## Is this safe?

Yes, with the caveat that any app toggle only ever *disables* (reversible any time), never
*uninstalls*, and the core-package safety list above is never bypassed. Network/ADB debugging
itself is the same feature Android's own developers intend for exactly this kind of control --
just turn it back off in Developer options if you'd rather not leave it on permanently.

## Credits

The debloat safety logic is adapted, with credit, from
[cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT licensed) -- a desktop tool with the
same goal, covering hundreds of real TV models' own known-safe lists. This integration doesn't
depend on that project directly; it's a from-scratch Home Assistant integration that reuses the
same validated safety approach.

## License

MIT
