# Changelog

All notable changes to Homie Dashboard are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [5.6.0] - 2026-12-31

🎆 **Happy New Year!** Thank you for using Homie Dashboard this year, and for every bug report, idea and contribution. This release makes Homie more reliable and lighter on your wall tablets, with more than 30 fixes. Wishing you and your home a great 2027!

### Added
- **Startup screen "Last used overview"** (Settings → Screens): the new default, and what the dashboard already did. "Overview 1" now really opens Overview 1.
- **Setup, Scenes: automations can be chosen too**, for homes where an automation sets the light scene. Scenes are listed first, then automations.

### Changed
- **Home stats tiles understand more states.** An alarm that is armed for the night, on vacation, arming or triggered counts as armed; a running climate unit, a playing media player and a person at home count as on. A tile whose entity is unavailable shows "—" instead of "Closed" or "Disarmed". If you swapped the two texts of a person tile to work around this, swap them back.
- **12 / 24 hour setting and language** now also apply to event times, sunrise and sunset, the motion log, the Calendar screen, the Overview 3 card and the Car screen.
- **Tyre pressure** shows decimals for bar and psi, and the warning levels follow the unit unless you set your own.
- **Siren On** in Overview 3 asks for confirmation first, like the Alarm screen.
- **Lighter effects** also stops the moving dots on the Solar screen.
- Small labels on several screens are a little larger and easier to read.

### Fixed
- **Scenes chosen in the setup wizard did nothing** when tapped in the Scenes popup.
- **Screensaver**: an earlier screen could stay on top of the next one, and screens stayed open after leaving it. It no longer vibrates when it changes screens.
- **Cameras, Solar and My Day** kept extra timers running when they were opened while already open, for example by the screensaver or an automation. For Cameras this multiplied the snapshot requests to Home Assistant.
- **Air conditioners** that were heating came back on cooling when switched off and on again.
- **Thermostat**: changing room right after a temperature change could send the new room's temperature to the first one. The middle room tabs also respond over their full width.
- **Overview 3**: adjusting two air conditioners shortly after each other lost the first change.
- **Motion log** showed the wrong camera name when a camera had no history.
- **Two home stats tiles with the same name** shared one value.
- **One photo with an invalid file name** stopped the dashboard from starting on every device.
- **"Clock (Digital)"** opened the analog clock from the screensaver, an automation or a link, and `?screen=overview1` was ignored.
- **Music**: the Pause button changes at once, and the controls stay on the player you chose while another one is playing.
- **Reset to defaults** also resets the theme, sensor panels, time-of-day themes and favorites.
- **Solar and Pet Stats** showed "NaN" or "unavailable" for sensors that are not reporting.
- **Overview 3 layout**: the dashboards menu fits on short screens, long song titles no longer squeeze the columns, the forecast keeps its style, and several timers or notifications wrap instead of being cut off.
- **Now Playing, large art**: Next and the volume buttons were cut off on portrait and small screens.
- **Weather** turned almost white in a thunderstorm on devices with animations switched off.
- **An open popup follows changes** made elsewhere, such as a remote or an automation.
- **Escape** closes only what is on top. A screen opened by an automation also closes the PIN keypad and the habit history.
- **My Day, to-do lists**: the last item removed elsewhere stayed on screen, a renamed item kept its old name, and a quick second tap did not undo the first. Lists show their own name.
- **My Day, events**: "All events" listed all-day events one day early in time zones ahead of UTC. Events that last several days or past midnight show on every day they cover, here and in the Calendar. My Day moves on at midnight when it stays open.
- **Calendar, week view**: correct on the days the clocks change, and it stays in the month you were looking at.
- **Siren and garage**: an unavailable siren or door says so instead of "Done". A siren with separate on and off entities can be switched off again after a reload, and one switch chosen for both buttons now switches off.
- **Thermostat screen** follows changes made elsewhere while it is open.
- **Startup screen and `?screen=` links** no longer fail on slow tablets for screens such as Solar, Indoor Presence and the digital clock.
- **PIN keypad**: Enter on a physical keyboard no longer opens the keypad again after disarming.
- Tablets signed in without administrator rights no longer cause an error in the Home Assistant log.
- Tapping White temperature on a light without colours caused an error, page dots went blank after Indoor AQI, and empty cards said "Loading…" forever.
- Guide: the doorbell automation no longer wakes the tablets when the doorbell goes offline. **If you copied it, add `not_to: [unavailable, unknown]` to its trigger.**

### Removed
- **The v4 `config.js` importer.** To bring v4 settings over, import them with 5.5.1 first (see [Upgrading from v4.x](README.md#upgrading-from-v4x)). The wizard still warns when an old `config.js` with its access token is left in `www`.

### Security
- Restoring a backup no longer switches on "let other users use the saved alarm code", and the Review step now lists that permission.
- The six GitHub code scanning alerts are resolved, and the outside actions in the GitHub checks are pinned to a fixed commit.
- README: describes what Home Assistant itself records when a saved alarm code is used.

### Performance
- The screen is refreshed only when an entity that Homie uses changes, instead of on every change in Home Assistant. Overviews 2 and 3 are refreshed only while they are showing.
- The clock no longer redraws on every frame.
- Camera snapshots and closed video connections are released from memory.
- Calendars are only checked while the clock, Overview 3 or My Day is showing.

### Internal
- Removed code that only the importer used, and merged duplicated helpers.

## [5.5.1] - 2026-12-26

### Added
- **German translation** of Home Assistant's setup and options dialogs for Homie (thanks @lejacobdev, #33).

### Security
- **Setup wizard: a warning when the old v4 `config.js` is still in `www`.** Home Assistant serves that folder without a login, and the file contains a long-lived access token, so the wizard now says to delete the file and revoke the token after importing.

### Deprecated
- **The v4 `config.js` importer** in the setup wizard will be removed in the next feature release. Anyone still on v4 should upgrade and import now.

## [5.5.0] - 2026-12-18

### Added
- **Open a screen from an automation without loading a new page.** Fire the event `homie_dashboard_show_screen` with `screen: clock` (any of the `?screen=` link names) and the Homie that is already open switches to that screen. This avoids the second window and the Home Assistant sidebar that a Companion app `command_webview` notification can bring up. Popups, Settings and the Dashboards screen close first, so the screen is never hidden underneath. If the tablet is asleep when the event arrives, the screen opens when it wakes, provided that is within a minute. Home Assistant only lets administrator users listen for custom events, so the account Homie is signed in with on the tablet must be an administrator.
- **Several tablets: name each one** in Settings → Behavior → This device (lower case, for example `office`), then add `device: office` to the event so only that tablet reacts. Without `device` every tablet reacts, as before.
- **"Ready" event for scripts** (`homie_dashboard_ready`, with the tablet's `device` name): sent every time Homie connects or the screen wakes up, so a script that wakes a sleeping tablet can wait for it and the screen opens on the first try.
- **New guide: [Open screens from automations and Alexa](https://github.com/Big-Edge2297/homie-dashboard/blob/main/docs/automations-and-alexa.md)**: a start-to-end setup with ready-to-use scripts, including Now Playing on the tablet next to the Echo that starts playing, Alexa routines such as "Alexa, show the weather", and turning a tablet's screen off.
- **Status tiles can use your control buttons**: a tile can take its state from one of the buttons at the bottom of the overview (Air Con, Purifiers, Lights and so on) instead of a single entity, so you no longer need a separate group in Home Assistant. The text can include how many are on, for example `{n} On`. Setup → General → Home Stats → "Take the state from".
- **Status tiles for select entities**, for example a camera's recording mode: show the chosen option as it is ("Always"), or words such as "Recording" / "Off" with the options that count as on ticked in setup (by default every option except ones like "Never" or "Off").
- **Memories: choose how long each photo stays on screen**: Settings → Screens → Memories, 10, 20, 30 or 60 seconds (default 20, as before).
- **Cameras: recording shown in the grid**: a camera that is recording shows "· REC" (in red) after its name, for example LIVING · REC. The camera's Recording mode decides: Always shows REC, Never never does (Home Assistant's camera state is not reliable for this with UniFi Protect). With Detections, Adaptive or Schedule, or for a camera without a recording mode, REC shows while Home Assistant reports the camera as "recording". Checked every few seconds.
- **Cameras: each device learns which channel it can play.** A tablet often cannot show a camera's 4K channel ("no video received") while a PC can. When a lower channel then plays, that tablet starts with it next time instead of waiting for the 4K attempt to fail again; the PC keeps 4K. Only a channel the device cannot show is skipped (a connection problem never is), and every 7 days the better channel is tried again.
- **"Lighter effects" for slower tablets** (Settings → Behavior → This device, per tablet): switches off the blur behind popups and panels and behind the music artwork, a few other heavy effects (blurred weather clouds, the fine grain over the overview), and makes size changes (popup width, rooms and controls sliding open, settings sections) happen at once instead of animating. Fades and colours still animate.
- **Setup: search in every entity list.** Every place where you pick one entity (Home Stats, Floor Sensors, Weather, Alarm, Car, Air Quality, Solar, Pet, Presence, the camera motion sensors and more) is now a search box: type part of the name or entity id and pick from the matches, with the arrow keys and Enter on a computer. Entities Home Assistant files under "Configuration" or "Diagnostic" are in their own group at the end of the list.
- **Setup: what you selected is shown first.** In the lists you tick (Notifications, Lights, Switches, Cameras, Music and the others) the selected entities are listed at the top of the card, the latest one first, so you can see at a glance what is chosen.
- **Use the mouse like a finger on a computer**: dragging with the left mouse button swipes between the Overview screens, flips carousels, scrolls lists and popups, and swipe-to-close works. A drag never counts as a click, and touch screens are unchanged.

### Changed
- **Volume is two tap buttons** (speaker − and speaker +) instead of a slider popup, in every player: full-screen Now Playing (portrait and landscape), the overview music player and the Overview 3 music card. Tap for 5 %, hold to keep going; a small pill shows the new level and quick taps are sent as one request. The buttons also work with a keyboard.
- **Now Playing: the Browse (folder) button** moved to the left of the playback controls, mirroring the volume buttons on the right.
- **Overview music player tidied up**: a smaller speaker pill that cuts a long name off with "…" (also on the Overview 3 card), and no separate button to open Now Playing next to the volume.
- **Dashboards screen fits on one screen**: four categories (Car moved to Home Life, Insights to Comfort & Energy), and the tiles scale down when the screen is short.
- **New README banner**: the feature tiles now read Setup wizard, Dashboards, Themes, Fonts, Languages, Controls, Insights, Alexa Voice and Kiosk Satellite (Alexa Voice replaces Touch-first).
- **Device names are lower case**: capitals typed in Settings → Behavior → This device are changed to lower case, matching the name Homie sends in its "ready" event.

### Fixed
- **"Too many login attempts" IP ban after a tablet slept overnight.** Photo links are signed and last 12 hours. After a long sleep the Photo Frame requested expired links, Home Assistant counted each rejected request as a failed login, and the frame skipped through every photo within a second, which got the tablet banned. Homie now never requests a link older than 10 hours (it fetches fresh ones first), refreshes the links when the screen wakes after a long sleep, and the Photo Frame never sends failing requests in a burst: after a failure it gets fresh links once, and if photos still fail it waits for the next slide instead of trying the next photo at once.
- **Photos whose file name contains `#`, `?` or `%` could not load** and each attempt counted toward the IP ban: the signature was cut off from their link. These photos now load normally.
- **Car image and other photos not loading after the tablet slept overnight** (expired links): they are refreshed on wake, and a photo that fails is retried once with a fresh link.
- **Screen requests lost after a tablet had slept**: a sleeping tablet could keep a dead connection that still looked open, so a request to open a screen was lost. Homie now checks the connection every time the screen wakes and reconnects at once if it is dead. A connection attempt that never completes is abandoned after 15 seconds and started again.
- **"Connection lost" bar flashing when a tablet wakes up**: it only appears after the connection has been down for a few seconds. After a renewed session the bar no longer keeps the "session expired" text.
- **Now Playing showed the previous song for up to half a minute after skipping, and 0:00 when music started**: some players (such as Spotify) only report a new song when Home Assistant next asks them, every 30 seconds. Homie now asks for an update when another player reports a new song, when music starts and after its own next and previous buttons, at most a few times a minute per player.
- **Now Playing time wrong or negative ("-2:-7") when the device clock differs from Home Assistant's**: the position is corrected for the difference and stays between 0 and the song length. The overview player and the Overview 3 card now count every second, like full-screen Now Playing.
- **Swiping on a full-screen screen also flipped the overview underneath**: a sideways swipe on Now Playing (its carousel), Weather, Solar, the Clock and other full-screen screens also moved the hidden overview to the next page, so closing the screen landed on a different overview. Only swipes on the overview itself switch it now.
- **Weather forecast stuck on "Loading…" when opened by a link**: forecasts requested before Home Assistant had connected now load as soon as it is ready.
- **Car screen not opening from a link** (`?screen=car`), and **cut off on shorter wall displays**.
- **Car kept updating in the background** after it had been opened twice (for example by an automation) and closed.
- **A camera stayed on choppy snapshots in the camera grid** while full screen played it live: the grid only tried the camera's lighter channels (low, then medium) and gave up when those failed. It now skips channels Home Assistant reports as unavailable and falls back to the channel chosen in setup, like full screen does.
- **Closing a camera that was open full screen left the Cameras screen** and went back to the overview. The close gesture now returns to the camera grid; from the grid it closes the Cameras screen as before.
- **Doorbell rung again while its camera was showing** left an extra picture timer running after it closed, fetching the camera picture every second.
- **Doorbell: pressing the bell did not open the camera** unless the doorbell entity was an automation. The event, button, input button and binary sensor entities offered in setup now work too (for example `event.entry_camera_doorbell`); a device or Home Assistant restarting does not count as a ring.
- **Doorbell with the tablet's screen off**: the ring was missed, because a tablet with its screen off cannot hear it. When a tablet wakes up or reconnects, Homie now opens the doorbell camera if the bell rang in the last minute (never twice for the same ring). This needs the doorbell's event or button entity, which keeps the time of the last ring; setup now recommends it. The guide has an automation that turns the tablets' screens on when someone rings.
- **Solar: the flow lines kept animating** when there was no solar, battery or export flow.
- **My Day: calendar event cards had lost their card style** (background, border and spacing); they match the To-Do and Meals cards again.
- **My Day without habit/mood helpers sent requests for an empty entity** every time it synced (Home Assistant answered "not found"). Without the helpers set up, habits and mood now simply stay on the tablet.
- **Setup: entities Home Assistant files under "Configuration" or "Diagnostic" could not be picked**, for example a camera's privacy-mode switch, and one already chosen showed as "(not found)". They are now listed in their own group at the end of each entity list, and in the tick lists they show while chosen or when you search for them.
- **Overview status tiles with long names** (issue #32) ran off the edge of the screen; the row now fits the space and stays centred.
- **After an update a tablet could keep old copies** of some of Homie's files; they are now loaded with the version number, so an update is always picked up.

### Performance
- Closed full-screen screens (Now Playing, Weather, Solar, Clock, Cameras, Alarm and the others) are fully hidden and no longer keep animating behind the overview.
- Music and photo-frame progress bars are drawn without re-laying out the page every second.
- The overview's status tiles are only measured again when their text or the screen size changes, and the speaker pill is only rebuilt when the speaker changes.
- Popups such as Air Con and Bath open first and add their cards on the next frame.

### Internal
- About 400 lines of unused styles and the old volume-slider code removed, along with a few unused functions and out-of-date comments. Style values that were always overridden were removed, rules split in two were merged, and repeated inline styles were replaced with classes.
- New tests: signed photo links with special characters, and versioned file links matching the release version.

## [5.4.0] - 2026-12-06

### Changed
- **Brighter backgrounds.** The themed Overview background is about one step brighter in every Bloom intensity setting (Subtle, Vivid and Radiant), with softer blooms that reach further into the screen and a slightly lighter base. Everyone keeps their chosen setting; each one just looks brighter.
- **Lighter highlight colour in four themes.** Arctic Cyan, Amethyst Purple, Solar Yellow and Crimson Red used a highlight colour darker than their accent, which made highlighted values (for example "On") hard to read on the brighter background. They now use a lighter highlight.
- Refreshed README screenshots for the Overview screens and all themes.

- **Clear message when a dashboard isn't set up.** Tapping Indoor AQI, Indoor Presence, Thermostat, Cameras, Weather, Solar, Pet Stats or Now Playing with nothing chosen used to do nothing (AQI, Thermostat), open a blank screen (Presence, Cameras, Now Playing) or show rows of dashes (Weather, Solar, Pet Stats). A short message now explains what is missing and offers to open the Setup wizard. Startup and screensaver stay silent.
- **Setup wizard has its own button.** It moved out of About into a new Setup entry in Settings, between Behavior and About.
- **Presence history window:** the "hours" setting is gone from Settings > Behavior and from the Setup wizard, because it clashed with the 3, 6, 12 and 24 hour buttons on the Presence screen. Those buttons are now the only control, and the default is 24 hours. A window already chosen on a device is kept.

### Fixed
- **Time of Day theme:** tapping Morning, Afternoon, Evening or Night opened its list and then closed the whole section straight away. The slot now opens in place and picking a theme keeps it open.
- **Language setting:** changing the language before My Day had been opened raised an error that stopped the clock and My Day labels from updating straight away. It now applies immediately.
- **Overview status row dividers:** since 5.3.1 the dividers in the second row no longer lined up with the first row, because each tile was sized to its own label. All tiles now share one width (a fifth of the row, or the widest label when that is wider), so rows line up, a short last row stays centred and long labels never overlap.

## [5.3.1] - 2026-12-05

### Fixed
- **Overview status row:** with only a few status tiles, long labels (for example "Charger Cable" next to "Status Charge Mode") overlapped each other. This came from the centring added in 5.3.0. The tiles are now laid out in centred rows of up to five, and each tile is at least as wide as its label. Reported in #32.

## [5.3.0] - 2026-12-05

A reliability and polish release from two full audits. It includes everything planned for 5.2.1, which was never published.

### Fixed
- **No endless reconnecting after Home Assistant rejects the session.** Before, a tablet whose session had been revoked tried to sign in again every 30 seconds with the same token, which could get its address banned. It now stops, shows "Home Assistant session expired", asks Home Assistant for a new token once, and tries again only when a different token is received (for example when the screen wakes up or the network returns, at most once a minute).
- **The dashboard no longer stays blank when the browser blocks storage.** Saving or reading the theme, the exit-gesture hint, the version check and the background mode now fail quietly.
- **Car is now available as a Startup screen and in the Screensaver rotation** (the option shows once a car is set up). The `?screen=car` link already worked.
- **The status row on the Overview** (Doors, Windows, Alarm and so on) now centres a short last row, and its dividers are consistent.
- **Long plant names** in the Plants card are cut off with "…" instead of wrapping and pushing their row out of line.
- **A photo address with a null character** now answers "not found" instead of a server error.
- **Media player pictures** are quoted safely when used as a background.

### Changed
- **Less work on busy systems.** The screen is redrawn at most once every 200 ms, however many state changes Home Assistant sends (power meters, trackers and similar), which saves battery and CPU on tablets.
- **The photo list is remembered** until a photo folder changes, instead of being read from disk on every page load.
- **Bundled font files are cached by the browser** (they never change within a release), so a tablet reload downloads less. The dashboard code itself is still never cached, so updates arrive straight away.
- **Calmer calendar month view:** the tint on days with events is softer, so events and today stand out more.
- **Reduced motion:** when the device is set to reduce motion or remove animations, Homie's animations and transitions finish instantly.
- Entity IDs are now encoded in the addresses used to talk to Home Assistant (hardening; normal IDs are unchanged).
- The Cameras step now says that TURN credentials are visible to every signed-in user.
- **README screenshots are sharper:** captured at twice the resolution and saved at 1600×1000.
- The README documents the browser version Homie needs, who can read and change the configuration, and that removing the integration keeps your settings. `SECURITY.md` now links the private reporting page and says only 5.x is supported.

### Removed
- Unused code: the old Overview 3 alarm highlight block (it read a setting that does not exist; the alarm badge is updated elsewhere), `closeSecurityOverlay`, `toggleModeLauncher`, `carRefresh` and two unused variables.

### Development
- Added unit tests for the photo folder checks (`tests/`), and a "Code checks" job that runs them and checks the JavaScript syntax. The Validate workflow runs with read-only permissions.
- Dependabot now keeps the GitHub Actions used by the workflows up to date.

## [5.2.0] - 2026-11-27

**Homie Dashboard is now in the Home Assistant Marketplace.** This release also adds the Kiosk Satellite guide with `?screen=` deeplinks, a new Car dashboard, a redesigned setup wizard, and every security fix from 5.0.0 to 5.1.3.

| Feature | What's new |
|---|---|
| 🛒 **Marketplace** | Install from Settings → Marketplace on Home Assistant 2026.11 or newer |
| 📱 **Kiosk Satellite** | Step-by-step guide and `?screen=` deeplinks to open any screen from an automation |
| 🚗 **Car dashboard** | Fuel, service, security, tyres, location and activity, with BMW CarData auto-detect |
| 🧙 **Redesigned setup wizard** | Six sections, new tabs for air quality, alarm, pet, plants and more, and no JSON editing needed |
| 🔐 **Security** | All fixes from 5.0.0 to 5.1.3 included |
| 📖 **New README** | Screenshots of every screen and collapsible guides |

### Added

#### Marketplace
- **Official Marketplace integration.** Homie Dashboard is now part of the default catalog of the Home Assistant Marketplace (the former HACS default repositories), so you can find it by searching. On Home Assistant 2026.11 or newer, open **Settings → Marketplace**, search for **Homie Dashboard** and click **Install**. On older versions, install it manually. The README has both sets of steps.

#### Kiosk Satellite and wall tablets
- **Kiosk Satellite guide** (`docs/kiosk-satellite.md`). Connect Kiosk Satellite to Home Assistant, create the Remote Management token, add the REST commands, and use the example automations provided in the guide: open Now Playing while music plays, and switch the tablet screen on and off with a presence sensor. Includes a troubleshooting table.
- **Open a screen from a link.** `/homie-dashboard?screen=nowplaying` (or any Startup screen name) opens that screen for one visit, so an automation can show a screen on a wall tablet with a kiosk app such as Kiosk Satellite or Fully Kiosk. `car` is accepted too. If the dashboard is already open and the address changes, it switches without a reload.

#### Car dashboard
- **Car dashboard.** A new full-screen dashboard for your car, with BMW M styling and a soft grey-blue background. Built and tested with the BMW CarData integration, and usable with any car integration because every sensor is chosen in the wizard. One Overview screen shows:
  - fuel ring and range (the ring turns red below 10%) and mileage;
  - service status (service, engine oil, brake fluid, vehicle check);
  - security: lock, alarm, doors, windows, hood and tailgate;
  - tyre pressures against their targets (amber from 10 and red from 30 units away, adjustable) with the tyre diagnosis;
  - location with distance from home, heading and a small radar;
  - recent activity and connection status.
- **Car step in the setup wizard** to pick each sensor, with **auto-detect** for the BMW CarData names, manual tyre targets, tyre thresholds, a home location (defaults to Home Assistant's), the car name, and a subtitle.
- **BMW M styling is optional.** A toggle in the Car step turns off the M stripes and swaps the M blue for a neutral steel blue, for other brands. The car's **name** and **subtitle**, shown in the top-left corner, are set in the same step.
- A **Car** button in the Dashboards hub and a **Car** toggle in Settings. The button only appears once a sensor is chosen.
- **Activity** looks back 48 hours by default, with a setting in the Car step (1 hour to 7 days). It keeps up to 50 events and scrolls, shows plain words instead of raw sensor values (Open/Closed, Locked/Unlocked, Not armed, Moving), and shows dates for older events.
- **Car picture:** copy a transparent PNG to `/config/homie_dashboard/car/`. It is served through the same authenticated, signed-link endpoint as the other photos.

#### Setup wizard: new layout
- **Six sections with sub-tabs.** The long row of 27 steps is now six numbered sections: Welcome, General, Pills, Dashboards, Advanced and Review & Save. General holds Alexa timers, Floor Sensors, Greeting, Home Stats, Notifications and Travel Time. Pills holds Bath, Blinds, Climate, Lights, Plants, Scenes and Switches. Dashboards holds Air Quality, Alarm, Calendar, Cameras, Car, Music, My Day, Pet, Presence, Solar and Weather. The tabs inside a section are sorted A to Z, a section reopens on the tab you used last, and Back and Next still walk through every step in order.
- **The Home step is split into four tabs.** Weather, Alarm, Music and Calendar each have their own tab. The Alarm tab holds all alarm settings: alarm panel, code, status groups, and siren and garage buttons.
- **"Climate & more" is now "Climate"** (Air Con and Purifiers), with Blinds and Switches in their own tabs.
- **Backup & restore.** Download all your settings as one file and restore them on another Home Assistant or after a reinstall. It lives in the Welcome step. The alarm code is never exported, and photos are not included.
- **Reset everything has proper safeguards.** It is now a Danger zone in the Advanced step. A warning dialog lists what is deleted, offers a backup download, and only enables the button after you tick "I understand" and type RESET. It returns Homie to a new installation; photos are kept.

#### Setup wizard: new and reworked tabs (no more JSON)
- **Switches** can now include **automations** next to switches and on/off helpers (the search box finds them), and you can toggle them on and off from the Switches popup.
- **Air quality.** Choose the outdoor AQI, PM2.5, PM10, CO and NO₂ sensors for the weather screen (with **auto-detect**), then add the rooms of the Indoor AQI screen: a name, an icon and up to seven sensors per room (temperature, humidity, CO₂, TVOC, PM2.5, NOx and air quality index). Sensor lists show the matching type first. The Good and Fair levels of the room index are adjustable. A card also changes the limit, label, colour and message of each outdoor AQI level, with add, remove and reset to defaults. The last level always covers everything above. Existing `aqi` and `indoorAqi` settings are picked up automatically.
- **Alarm.** The Windows, Doors, Motion and Garage tiles of the Alarm screen can be chosen here (with a short explanation of how to create the groups with Home Assistant helpers). The **siren and garage buttons** are configurable too: choose your own siren, switch or cover (or separate buttons, scripts or scenes), and Homie runs the matching Home Assistant action. On and Off can be a **siren** entity, Open and Close can be a **cover** entity, and an optional **siren status entity** shows whether the siren is sounding on the Alarm screen. An imported v4 setup keeps working.
- **My Day.** The meal slots, the daily habits, the mood picker and the habits and mood sync helpers, in one place. The Habits & mood tab is merged into it, the meal slots moved over from Greeting (now just Greeting), and the sync helpers moved over from Calendar. The meal calendar stays in the Calendar step.
- **Pet.** Pet name, a switch to hide the Pet button, and every entity of the Pet screen: litter box (uses today, last used, uses since last clean, reset automation, Toggle Clean helper), feeder (feedings, food, desiccant, desiccant lifetime) and water fountain (volume, filter life), plus the thresholds and colours of the litter usage chart.
- **Bath.** The bathroom toggles (water heater, fans, towel warmers). Add your own sections (for example House, Main Bath, Ensuite), reorder them, and choose a section for each toggle. An imported v4 Bath group, with or without sections, is picked up automatically; one with expandable rows is kept unchanged.
- **Plants.** Plant moisture sensors (with names), the dry and wet levels, and the irrigation switches. An imported v4 Plants group is picked up automatically. The Plants button shows as soon as plant sensors are chosen, with or without irrigation switches.
- **Notifications, Alexa timers and Travel time.** Notifications has a note on which entity types can be dismissed by tapping. Alexa timers uses the Echo "next timer" sensors, labelled by room. In Travel time, each journey has its own sensor, label, days of the week and start and end hour. A warning shows when a travel time can never appear. A travel time saved as a single entry by an older version is picked up and kept working.
- **Cameras:** snapshot refresh, live video (full screen and grid), status label and grid quality, and **own STUN or TURN servers**. The servers are needed only to watch live video from outside your network (the Google fallback was removed in 5.1.3). One server per line, with an optional user name and password for TURN. It used to be the `cameraIceServers` JSON setting.
- **Music:** how long the player stays after playback stops.
- The **Advanced step** no longer lists air quality or pet stats, since they have their own tabs.

#### Documentation
- **README rebuilt** with generated screenshots of every dashboard, entity screen and theme (a demo home with made-up devices), collapsible guides, and a link to the Kiosk Satellite guide.

### Changed
- **v4 siren, garage and siren status settings are moved into the Alarm tab** when the wizard opens, and are removed from the saved config once you save. The buttons behave exactly as before. If a single siren or cover entity is also set, the v4 list is left alone and still takes priority.
- **The Advanced step no longer shows a JSON box** unless the config holds settings that have no step. Everything that has a step is hidden from it and kept safe.
- **The System screen follows the Marketplace.** From Home Assistant 2026.11 HACS is built in as the Marketplace, which no longer answers the commands the two HACS cards used. They now read **Marketplace** and **Marketplace Updates**, counting the repositories installed through it and their pending updates. On Home Assistant 2026.10 or older they still read HACS. Updates of installed repositories are counted once, in these cards, as before.

### Fixed
- **An updated panel script is picked up without a version bump.** The panel script address now includes a short fingerprint of the file, so a browser no longer keeps an old copy after you update the integration files.

### Security
- **Every security fix from 5.0.0 to 5.1.3 is included in this release.** That is the signed, authenticated photo endpoint (the old public media path is gone), the alarm code kept on the server and never sent to the browser, the saved code limited to admins, the bundled fonts, the escaping of names, labels and inline handler values, and the 5.1.3 fixes below.
- **The new Car dashboard and the new setup wizard options follow the same rules.** Values chosen in the wizard (icons, colours, presence type, greeting slots, level colours) are escaped or validated wherever they are shown, and the camera streams no longer use Google's public STUN server (see 5.1.3).

### Removed
- **Photo frame: seconds per photo** is no longer a setting. The photo frame advances every 20 seconds.

## [5.1.3] - 2026-11-26

### Security
- **Climate card.** The climate entity's state and target temperature are no longer put into the page as markup. Only the known modes (`cool`, `heat`, `fan_only`, `dry`, `auto`) set a mode class, and the target temperature is always shown as a number.
- **Setup values are escaped everywhere they are shown.** These values come from the setup wizard, which only admins can save, but they render for every user:
  - scene icons and colours, the outdoor air quality level colours, and the calendar colours (a colour must now be a plain colour value; calendar colours must be `#rrggbb`);
  - meal, habit and mood icons: built-in icons are drawn as before and anything else, such as an emoji, is shown as text;
  - the greeting slot names in the time-of-day theme settings, and the presence detection type (only `person` or `animal`).
- **Camera streams no longer fall back to Google's public STUN server.** When Home Assistant provides no ICE servers, no third-party server is contacted and the tablet's address is not sent to Google. Cameras on your own network work as before. If you view cameras from outside your network and need a server, add `cameraIceServers` in the Advanced step, for example `[{"urls": "stun:stun.example.com:3478"}]`.
- **Smaller fixes.** An error message in the camera history and the database size on the System screen are escaped, and a personal entity id was removed from the helper override list.

## [5.1.2] - 2026-11-24

### Security
- **Playing an item from the music library no longer breaks on special characters.** In the media browser, an item that can be played directly (a local file, a DLNA or Plex item, a streaming service track) passed its id and type to the click handler as plain escaped text. The browser decodes that text again before the code runs, so a name with an apostrophe broke the click, and a crafted name could run script inside the dashboard. These values now go through the same safe helper as the other handlers, so the handler receives the exact text.

### Changed
- **Releases now include `homie_dashboard.zip`.** HACS installs and updates from it (`zip_release` in `hacs.json`), and GitHub counts its downloads, which two new counters at the top of the README show. Nothing changes for you: update in HACS and restart as before. For a manual install, download `homie_dashboard.zip` from the release and extract it into `config/custom_components/homie_dashboard/`.

## [5.1.1] - 2026-11-17

### Security
- **Names and labels from Home Assistant are escaped everywhere they are shown.** Camera, music player, irrigation and room names (and titles from your music library) were written into the page as HTML in a few places. A name containing markup would have run as HTML inside the dashboard. The music source list, camera grid, camera filter chips, motion log and irrigation buttons now escape them.
- **Values in inline click handlers are passed safely.** Escaping text for HTML is not enough inside a handler such as `onclick="play('…')"`: the browser decodes it again before running the code, so an apostrophe could break out of the string. Handlers now receive their values through a proper JavaScript string encoder, and camera filter chips pass an index instead of the label. This also covers media browser items, to-do items, notifications, themes and sensor panels.
- The panel's start-up error message is shown as text only.

### Fixed
- Rooms, groups and camera filters whose name contains an apostrophe or a quote (for example "Kid's room") no longer break their click handler. Room and group ids are now built only from letters, digits and underscores, so two different names can never share an id either.
- **Tablets could get IP-banned.** The session token Homie uses lasts 30 minutes. A tablet that slept for a while woke up and sent several requests (calendars, for example) with the expired token, and Home Assistant counted each one as a failed login. The dashboard now makes sure the token is valid before every request and every WebSocket login, re-checks it when the screen wakes, and holds back further requests for a minute after any rejected request instead of repeating them.

## [5.1.0] - 2026-11-11

### Security
- **Photos are no longer served publicly.** Photo frame and background pictures are now delivered through an authenticated endpoint. The dashboard receives time-limited signed links (12 hours, tied to the signed-in session) and refreshes them automatically. The old unauthenticated `/homie_dashboard_media` path has been removed.
- **The alarm code is no longer sent to the browser.** It is stored privately in Home Assistant and added on the server when the dashboard arms or disarms through a new `homie_dashboard/alarm` command. The setup wizard never shows the saved code (it only shows that one is saved, and lets you replace or remove it). Codes saved by 5.0.0 are moved automatically on first start.
- **The saved alarm code is admin-only by default.** Other users (for example a wall-tablet user) are asked for the PIN. A new wizard option lets non-administrator users use the saved code as well.
- **No more requests to Google.** All 10 fonts of the font picker are now bundled with the integration (SIL Open Font License, licences included) instead of loading from Google Fonts.
- An error message in the media browser is now escaped before it is shown.

### Changed
- If no alarm code is saved, the dashboard asks for a PIN every time, as before.
- Photo and background selections are stored by a stable path. If you had chosen a background picture in 5.0.0, it resets once to the first picture.

## [5.0.0] - 2026-11-08

**Major release: Homie is now a Home Assistant integration installed through HACS.**
This is a breaking change for v4.x installs. See [Upgrading from v4.x](README.md#upgrading-from-v4x).

### Added
- **Home Assistant integration** (`custom_components/homie_dashboard`) with a config flow and a sidebar panel. Sidebar title, icon and an "administrators only" option can be changed from the integration's **Configure** button.
- **Setup wizard** to choose lights, scenes, air con, purifiers, blinds, switches, cameras (with motion sensors and doorbell), weather, sunrise/sunset, moon phase, alarm panel and code, music players and calendars. Rooms are suggested from Home Assistant areas, labels are cleaned up automatically, and scene icons and colours are picked from the scene name.
- **Import from v4**: the wizard finds your old `config.js` or lets you choose the file, and carries over every entity, label and setting. Custom control groups (for example *Bath* and *Plants*) are preserved unchanged.
- **Advanced editor** in the wizard for every other option (solar, garden, indoor air quality, presence, pet stats, home stats, security buttons, alarm groups and more).
- **Automatic photo detection**: drop images into `/config/homie_dashboard/photos/` (photo frame) and `/config/homie_dashboard/photos/background/` (overview backgrounds). No filename lists to maintain.
- **Setup wizard** shortcut in the dashboard under Settings → About.
- GitHub validation workflow (HACS and hassfest).

### Changed
- Settings are stored inside Home Assistant (`.storage/homie_dashboard.config`), so **HACS updates no longer overwrite your configuration**.
- The dashboard signs in with the logged-in Home Assistant session. The short-lived token is refreshed automatically, and the connection retries with a fresh token if it is rejected.
- The WebSocket address is now derived automatically from where Home Assistant is served. No server URL to configure.
- On-screen hints that mentioned `config.js` now point to the setup wizard or photo folders.
- Scenes without an icon or colour no longer render the text "undefined".

### Removed
- `config.js` and the Long-Lived Access Token requirement.
- The Lovelace resource (`homie-dashboard.js`) and the manual "Webpage" dashboard setup.
- Standalone installation by copying files to `config/www`. The dashboard needs the integration to sign in.

### Security
- No access token is stored in any file. Previously the token was kept in plain text in `config.js`.
- The alarm code is stored in Home Assistant's private `.storage` instead of a web-readable file.

### Migration notes
1. Keep a copy of your old `config.js` before removing the old entry from HACS.
2. Re-add the repository in HACS as type **Integration**, restart Home Assistant, add the integration and import your `config.js` in the wizard.
3. Delete the old *Webpage* dashboard and Lovelace resource, and **revoke the old Long-Lived Access Token**.

The v4.x code remains available as release `v4.3.0` and on the `legacy-4.x` branch.

## [4.3.0]
### Added
- New dashboard: Alarm
- New dashboard: Pet Stats

## [4.2.0]
### Added
- New Dashboards screen design
- New dashboard: Indoor AQI
- New dashboard: Insights
- New dashboard: Indoor Presence
- Favorites panel
- New Settings screen design

## [4.0.0]
### Added
- Card based overview screen
- Siren and garage/gate in security
- Plant moisture

## [3.7.0]
### Added
- Settings for clock 12/24hr and screensaver
- Hourly forecast in weather
- Moon phase in the sun arc
- Doorbell triggers a full screen camera when someone rings the bell
- Pop-up selector for music players instead of tap to switch

## [3.6.0]
### Added
- Time of Day Theme: apply different themes based on time of day
- Waze travel notification customizable for selected days and times
- Gesture settings for scroll from the top, scroll from the bottom and pinch to exit back to the overview
- More stats in the Solar dashboard

## [3.5.0]
### Added
- Countdown timers from the Amazon Alexa integration or other HA integrations
- Camera dashboard
- Solar dashboard

## [3.4.0]
### Added
- Trends in AQI and weather stats

## [3.3.0]
### Added
- HA check functionality for smart light bulbs and switches, passing the appropriate entities in Lights

## [3.2.0]
### Added
- HACS integration

## [3.1.0]
### Added
- 10 fonts in settings
- Swipe down from dashboards to return to the main screen

## [3.0.0]
### Added
- Settings cog to customize settings directly from the dashboard
- New overview screen with side controls
- Analog and digital clock dashboards
- Weather dashboard with adaptive weather conditions
- Mood tracker in My Day
- Habit and mood history for up to 30 days
- Volume control in music players
- Themed background based on theme selection
- Bloom intensity for brighter/darker background
- Greeting and dashboard name personalization
- Weather pop-up in the main overview screens
- Language selection

## [2.1.0]
### Added
- Support for more than 2 music players
- Hide top right buttons
- Sensor row customization

## [2.0.0]
### Added
- Separate configuration file for much easier setup
- Now Playing dashboards: 2 full screen music dashboards
- My Day dashboard: calendar, to-do, meals, habits
- Memories dashboard: digital photo frame
- Thermostat dashboard

## [1.1.0]
### Added
- Support for Spotify and Music Assistant
- Support for media browsing
- Alarmo controls

## [1.0.0]
First release.
- 9 themes
- Works both vertically and horizontally
- Fullscreen on first tap
- No pinch-zoom, no text selection
- Very responsive and fast entity status updates
- Pop-ups with many entities use a room accordion
- Notifications and reminders
- Music playback and controls
- Haptic feedback on supported Android devices

[5.6.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.6.0
[5.5.1]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.5.1
[5.5.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.5.0
[5.4.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.4.0
[5.3.1]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.3.1
[5.3.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.3.0
[5.2.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.2.0
[5.1.3]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.1.3
[5.1.2]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.1.2
[5.1.1]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.1.1
[5.1.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.1.0
[5.0.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v5.0.0
[4.3.0]: https://github.com/Big-Edge2297/homie-dashboard/releases/tag/v4.3.0
