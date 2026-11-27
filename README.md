<p align="center"><img src="Branding/sonashare-logo.png" alt="SonaShare" width="420"/></p>
<h3 align="center">Screen capture, file sharing and productivity tool for the Sona family</h3>

> **SonaShare is based on ShareX (GPL-3.0), https://github.com/ShareX/ShareX**
>
> SonaShare is a renamed fork of ShareX, made by Acad Arch Solutions. All credit for
> the original application goes to the ShareX Team and its contributors. SonaShare is
> distributed under the same licence, the GNU General Public License v3.0
> (see [LICENSE.txt](LICENSE.txt)). The upstream copyright notices are kept in every
> source file.

## What is different from ShareX

* **Name and identity.** The product, executable (`SonaShare.exe`), assemblies, namespaces
  (`SonaShare.*`), settings folder, app id (mutex and installer id), shell integration and
  icons are SonaShare. SonaShare can be installed next to ShareX without sharing settings.
* **SonaShare server preset.** A "SonaShare" custom uploader ships by default. It uploads to
  the SonaShare server (`http://77.216.136.40:5000`), a fork of
  [Zipline](https://github.com/diced/zipline). Paste your server token into the
  `Authorization` header, or import the `.sxcu` config from the server (Settings, Generate
  uploaders, ShareX).
* **Updates (see below).** SonaShare never installs or advertises upstream ShareX releases.
* **Upstream channels removed.** The Donate, X, Discord, Reddit, Steam and Microsoft Store
  links of upstream were removed from the menus and About dialog. The About dialog has a
  "Based on ShareX (GPL-3.0)" section with the credits and licence.

## Updates

The update check points at the **SonaShare GitHub releases**
(`https://api.github.com/repos/manatsa/SonaShare/releases`), never at upstream ShareX.

SonaShare ships as a zip (`SonaShare-<version>-win-x64.zip`), not as an installer. When a newer
SonaShare release exists, SonaShare tells you and opens the release download in your browser.
It does not download or run anything by itself. You can turn the automatic check off in
Application settings. "Check for updates" in the main menu and the About dialog opens
https://github.com/manatsa/SonaShare/releases.

## Settings location

* Personal folder (settings, history, screenshots): `Documents\SonaShare`
* Personal path override: `%LOCALAPPDATA%\SonaShare\PersonalPath.cfg`

## Building

SonaShare targets .NET 11 (`net11.0-windows`). It builds on Windows, and it cross-compiles on
macOS or Linux with the .NET 11 SDK:

```sh
dotnet publish SonaShare/SonaShare.csproj -c Release -p:Platform=x64 -r win-x64 \
  --self-contained true -p:EnableWindowsTargeting=true -o out/SonaShare
```

The GitHub Actions workflow `.github/workflows/build.yml` builds on `windows-latest` and uploads
`SonaShare-<version>-win-x64.zip`. Tags `v*` publish a GitHub release.

The rename from ShareX was scripted: see [`Scripts/rebrand.py`](Scripts/rebrand.py).

## Licence and attribution

* SonaShare: GPL-3.0, see [LICENSE.txt](LICENSE.txt). The source is public at
  https://github.com/manatsa/SonaShare as the GPL requires.
* Based on ShareX, Copyright (c) 2007-2026 ShareX Team, https://github.com/ShareX/ShareX
* SonaShare modifications: Copyright (c) 2026 Acad Arch Solutions.
* Third-party libraries keep their own names and licences, see [Licenses](Licenses).
* Feature documentation for the tools inherited from ShareX lives at https://getsharex.com/docs.
