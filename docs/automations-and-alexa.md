# Open screens from automations and Alexa

This guide sets up, from start to end, wall tablets that switch Homie screens on request: Now Playing opens by itself when music starts on an Echo, *"Alexa, show the weather"* shows the weather on the tablet next to you, and *"Alexa, turn off the screen"* turns that tablet's screen off.

[← Back to the README](../README.md)

**On this page**
[What you will set up](#what-you-will-set-up) · [Before you start](#before-you-start) · [1. Prepare each tablet](#1-prepare-each-tablet) · [2. Test the screen event](#2-test-the-screen-event) · [3. Install Alexa Media Player](#3-install-alexa-media-player) · [4. Add the main scripts](#4-add-the-main-scripts) · [5. Add a script for each screen](#5-add-a-script-for-each-screen) · [6. Show Now Playing automatically](#6-show-now-playing-automatically) · [7. Make the scripts available to Alexa](#7-make-the-scripts-available-to-alexa) · [8. Create the Alexa routines](#8-create-the-alexa-routines) · [9. Test everything](#9-test-everything) · [Wake the tablets when the doorbell rings](#wake-the-tablets-when-the-doorbell-rings) · [Only one tablet, or no Echo](#only-one-tablet-or-no-echo) · [How it works](#how-it-works) · [Troubleshooting](#troubleshooting)

## What you will set up

Each Android tablet runs Homie in the Home Assistant Companion app and stands next to an Echo. Home Assistant can then:

- **Open a screen on a tablet** (Now Playing, Weather, Clock, Cameras and so on) without reloading the page.
- **Wake a tablet whose screen is off** first, and wait until Homie is connected, so the screen opens on the first try.
- **Pick the right tablet by itself**: the one next to the Echo you spoke to, or next to the Echo that started playing.
- **Turn a tablet's screen off.**

You will end up with:

| What | Used for |
|---|---|
| Script **Tablet - Show screen** | Wakes the right tablet and opens a screen. Everything else calls this one. |
| Script **Turn off tablet screen** | Turns off the screen of the right tablet. |
| Scripts **Show weather**, **Show clock**, **Show Now Playing** … | One small script per screen, for Alexa. |
| Automation **Tablet - Now Playing on Echo** | Opens Now Playing when an Echo starts playing, and goes back to the overview when it stops. |
| Alexa routines | *"Alexa, show the weather"* and so on. |

If you use Kiosk Satellite instead of the Companion app, see the [Kiosk Satellite guide](kiosk-satellite.md).

## Before you start

You need:

- Homie Dashboard 5.5.0 or newer.
- The Home Assistant **Companion app** on each tablet, signed in with an **administrator** account. Home Assistant only lets administrator users listen for and send custom events, which is how Homie receives the screen requests.
- An Echo in each room with a tablet, and the Alexa app on your phone.
- To use Alexa voice commands: **Home Assistant Cloud** (Nabu Casa) or the manual [Alexa Smart Home skill](https://www.home-assistant.io/integrations/alexa.smart_home/).

The examples use two rooms. Replace these names with your own everywhere you see them:

| In the examples | What it is | Where to find yours |
|---|---|---|
| `living`, `office` | The Device name you give each tablet in Homie (step 1) | You choose it |
| `mobile_app_living_room_tablet` | The tablet's notify service, without `notify.` | **Developer tools → Actions**, type `notify.mobile_app` |
| `binary_sensor.living_room_tablet_interactive` | The tablet's Interactive sensor (step 1) | **Settings → Devices & services → Entities**, search `interactive` |
| `media_player.echo_living_room` | The Echo in that room (step 3) | **Settings → Devices & services → Entities**, search `media_player.echo` |

## 1. Prepare each tablet

Do this on every tablet.

1. **Sign in with an administrator account** in the Companion app.
2. **Open Homie on start.** In Home Assistant on the tablet, open your **profile** (bottom left) and set **Dashboard** to **Homie** for this device, so the app always opens on Homie.
3. **Name the tablet in Homie.** Open Homie **Settings → Behavior → This device → Device name** and type a short name in lower case, for example `living` or `office` (Homie changes capitals to lower case). Each tablet needs its own name, and the `device` in your scripts must be written the same way.
4. **Turn on the Interactive sensor.** In the Companion app open **Settings → Companion app → Manage sensors → Interactive** and switch it on. It tells Home Assistant whether the screen is on (`binary_sensor.<tablet>_interactive`).
5. **Let notifications through.** In Android settings, turn off battery optimisation for the Home Assistant app, so the wake-up commands arrive while the tablet sleeps.
6. **Allow the screen timeout command.** The screen-off script changes the screen timeout. The first time it runs, the Companion app asks for the **Modify system settings** permission. Allow it (or allow it now under Android **Settings → Apps → Home Assistant → Modify system settings**).

Leave Homie open in the Companion app. A screen request switches the Homie that is already open. It does not start the app.

## 2. Test the screen event

Check that Homie reacts before you build anything on top of it.

1. On a computer, open **Developer tools → Events**.
2. Under **Fire an event**, set **Event type** to `homie_dashboard_show_screen`.
3. Set **Event data** to the following, using the Device name of one tablet:

   ```yaml
   screen: weather
   device: office
   ```

4. Select **Fire event**. That tablet switches to Weather. Try `screen: overview1` to go back.

The screen names are the same as the [`?screen=` link names](kiosk-satellite.md#1-test-the-deeplinks-first): `overview1`, `overview2`, `overview3`, `nowplaying`, `myday`, `memories`, `thermostat`, `clock`, `clock-digital`, `weather`, `cameras`, `solar`, `indooraqi`, `indoorpresence`, `alarm`, `pet`, `car`.

If nothing happens, see [Troubleshooting](#troubleshooting) before you go on.

## 3. Install Alexa Media Player

[Alexa Media Player](https://github.com/alandtse/alexa_media_player) adds your Echo devices to Home Assistant as media players. It also tells Home Assistant which Echo you spoke to last, which is how the scripts find the right tablet.

1. Install **Alexa Media Player** from **Settings → Marketplace** (HACS on Home Assistant 2026.10 or older) and restart Home Assistant.
2. Add it under **Settings → Devices & services → Add integration → Alexa Media Player** and sign in with your Amazon account.
3. Check that each Echo shows up as a media player, for example `media_player.echo_living_room`. In **Developer tools → States**, an Echo you just spoke to has the attribute `last_called: true`.

## 4. Add the main scripts

To add a script, open **Settings → Automations & scenes → Scripts → Add script → Create new script**, then the three dots (⋮) → **Edit in YAML**, paste the YAML and save. Check that the script's **entity ID** matches the one given here (it comes from the name). If yours is different, use your ID in the later steps.

### Tablet - Show screen

Entity ID: `script.tablet_show_screen`

This script finds the room (the Echo you just spoke to, or the Echo you pass in `echo`), wakes that room's tablet if its screen is off, waits until Homie says it is ready, and opens the screen. List your rooms once under `rooms`. `fallback` is the tablet used when no Echo matches.

```yaml
alias: Tablet - Show screen
description: >-
  Wakes the tablet in the room of the Echo you spoke to (or of the Echo given in
  "echo") and shows a Homie screen. With only_if_awake, does nothing when that
  tablet's screen is off.
fields:
  screen:
    description: Homie screen name (nowplaying, clock, weather, cameras, alarm, car ...)
    example: clock
  echo:
    description: Echo (media_player) whose room to use. Leave empty to use the Echo you spoke to.
    example: media_player.echo_living_room
  only_if_awake:
    description: When true, do nothing if the tablet's screen is off.
    example: false
variables:
  rooms:
    - echo: media_player.echo_living_room
      device: living
      notify: mobile_app_living_room_tablet
      awake: binary_sensor.living_room_tablet_interactive
    - echo: media_player.echo_office
      device: office
      notify: mobile_app_office_tablet
      awake: binary_sensor.office_tablet_interactive
  fallback: office
sequence:
  # No Echo given: ask Alexa Media Player which Echo was spoken to last
  - if:
      - condition: template
        value_template: "{{ (echo | default('')) == '' }}"
    then:
      - action: alexa_media.update_last_called
      - delay:
          milliseconds: 500
  - variables:
      room: >
        {% set ns = namespace(r = none) %}
        {% for r in rooms %}{% if ns.r is none and ((echo | default('')) == r.echo or
        ((echo | default('')) == '' and is_state_attr(r.echo, 'last_called', true))) %}{% set ns.r = r %}{% endif %}{% endfor %}
        {{ ns.r if ns.r is not none else (rooms | selectattr('device', 'eq', fallback) | first) }}
  - if:
      - condition: template
        value_template: "{{ (only_if_awake | default(false)) and not is_state(room.awake, 'on') }}"
    then:
      - stop: Tablet is asleep, nothing to do
  - if:
      - condition: template
        value_template: "{{ not is_state(room.awake, 'on') }}"
    then:
      # ttl 0 and priority high: Android delays normal notifications while the tablet sleeps
      - action: notify.{{ room.notify }}
        data:
          message: command_screen_on
          data:
            ttl: 0
            priority: high
      # Wait until Homie on that tablet has reconnected (max 12 s, then carry on anyway)
      - wait_for_trigger:
          - trigger: event
            event_type: homie_dashboard_ready
            event_data:
              device: "{{ room.device }}"
        timeout: "00:00:12"
        continue_on_timeout: true
      - delay:
          milliseconds: 500
  - event: homie_dashboard_show_screen
    event_data:
      screen: "{{ screen }}"
      device: "{{ room.device }}"
mode: queued
max: 5
```

### Turn off tablet screen

Entity ID: `script.turn_off_tablet_screen`

The Companion app has no "screen off" command, but it can change the screen timeout. This script sets it to 5 seconds, waits until the screen is off and sets it back. Change `600000` (10 minutes, in milliseconds) to your tablet's normal screen timeout. Use the same `rooms` list as above.

```yaml
alias: Turn off tablet screen
description: >-
  Turns off the screen of the tablet in the room of the Echo you spoke to, or of
  the Echo given in "echo". Does nothing if that tablet's screen is already off.
fields:
  echo:
    description: Echo (media_player) whose room to use. Leave empty to use the Echo you spoke to.
    example: media_player.echo_living_room
variables:
  rooms:
    - echo: media_player.echo_living_room
      device: living
      notify: mobile_app_living_room_tablet
      awake: binary_sensor.living_room_tablet_interactive
    - echo: media_player.echo_office
      device: office
      notify: mobile_app_office_tablet
      awake: binary_sensor.office_tablet_interactive
  fallback: office
sequence:
  - if:
      - condition: template
        value_template: "{{ (echo | default('')) == '' }}"
    then:
      - action: alexa_media.update_last_called
      - delay:
          milliseconds: 500
  - variables:
      room: >
        {% set ns = namespace(r = none) %}
        {% for r in rooms %}{% if ns.r is none and ((echo | default('')) == r.echo or
        ((echo | default('')) == '' and is_state_attr(r.echo, 'last_called', true))) %}{% set ns.r = r %}{% endif %}{% endfor %}
        {{ ns.r if ns.r is not none else (rooms | selectattr('device', 'eq', fallback) | first) }}
  # Nothing to do if the screen is already off
  - condition: template
    value_template: "{{ is_state(room.awake, 'on') }}"
  - action: notify.{{ room.notify }}
    data:
      message: command_screen_off_timeout
      data:
        command: 5000
        ttl: 0
        priority: high
  - delay: "00:00:12"
  - action: notify.{{ room.notify }}
    data:
      message: command_screen_off_timeout
      data:
        command: 600000
        ttl: 0
        priority: high
mode: queued
max: 3
```

**Test them.** Open each script and select **Run** (three dots → **Run** if needed). With no Echo spoken to recently, the `fallback` tablet reacts. To test a room, run **Tablet - Show screen** from **Developer tools → Actions** with:

```yaml
action: script.tablet_show_screen
data:
  screen: weather
  echo: media_player.echo_living_room
```

## 5. Add a script for each screen

Alexa runs scripts without extra data, so make one small script for each screen you want to ask for. Each one just calls **Tablet - Show screen**, which picks the tablet next to the Echo you spoke to. The script's name is the name Alexa will see, so keep it short and clear.

**Show weather** (`script.show_weather`):

```yaml
alias: Show weather
sequence:
  - action: script.tablet_show_screen
    data:
      screen: weather
mode: single
```

Make the others the same way, changing only the name and `screen`:

| Script name | `screen` |
|---|---|
| Show weather | `weather` |
| Show Now Playing | `nowplaying` |
| Show clock | `clock` |
| Show cameras | `cameras` |
| Show calendar | `myday` |
| Show photos | `memories` |
| Show home | `overview1` |

Any screen name from [step 2](#2-test-the-screen-event) works. **Turn off tablet screen** from step 4 needs no extra script.

## 6. Show Now Playing automatically

This automation opens Now Playing on the tablet next to the Echo that starts playing (also when you play Spotify on an Echo), and goes back to the overview two minutes after it stops. It passes the Echo to the script, so it does not depend on which Echo you spoke to.

Add it under **Settings → Automations & scenes → Create automation → Create new automation**, then the three dots (⋮) → **Edit in YAML**:

```yaml
alias: Tablet - Now Playing on Echo
description: Show Now Playing on the tablet next to the Echo that plays music, and go back to the overview when it stops.
triggers:
  - trigger: state
    entity_id:
      - media_player.echo_living_room
      - media_player.echo_office
    to: playing
    id: playing
  - trigger: state
    entity_id:
      - media_player.echo_living_room
      - media_player.echo_office
    from: playing
    for:
      minutes: 2
    id: stopped
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: playing
        sequence:
          - action: script.tablet_show_screen
            data:
              echo: "{{ trigger.entity_id }}"
              screen: nowplaying
      - conditions:
          - condition: trigger
            id: stopped
        sequence:
          # Only switch back when the screen is on; a sleeping tablet is left alone
          - action: script.tablet_show_screen
            data:
              echo: "{{ trigger.entity_id }}"
              screen: overview1
              only_if_awake: true
mode: queued
```

Options:

- To open Now Playing only on a tablet whose screen is already on, add `only_if_awake: true` to the `playing` branch as well.
- To stay on Now Playing after the music stops, delete the `stopped` trigger and its branch.
- A short pause between tracks does not switch back, because the `stopped` trigger waits 2 minutes. Change `minutes: 2` if you like.

## 7. Make the scripts available to Alexa

Alexa sees Home Assistant scripts as **scenes**.

**With Home Assistant Cloud (Nabu Casa):**

1. Open **Settings → Voice assistants → Expose**.
2. Select **Expose entities**, tick **Show weather**, **Show Now Playing**, the other screen scripts and **Turn off tablet screen**, and expose them to **Amazon Alexa**.
3. Say *"Alexa, discover devices"*, or in the Alexa app open **Devices → + → Add device → Other → Discover devices**.

**With the manual Alexa Smart Home skill:** add the scripts to the skill's `filter` (`include_entities`) in your configuration, restart Home Assistant, then discover devices.

The scripts now show up in the Alexa app as scenes with the same names. You can already say *"Alexa, turn on Show weather"*. The routines in the next step give you nicer phrases.

## 8. Create the Alexa routines

Make one routine per phrase in the Alexa app on your phone:

1. Open **More → Routines** and select **+**.
2. **Enter routine name**, for example *Show weather*.
3. **When this happens → Voice**, type the phrase without "Alexa", for example `show the weather`, and save it.
4. **Add action → Smart Home → Control scene** (on some app versions: **Smart Home → All Devices**), pick **Show weather** and save it.
5. Optional: **Add action → Alexa Says** to hear a reply, for example *"Here's the weather"*.
6. **From**: leave it as **Any device** (or *The device you speak to*). The script works out which Echo you spoke to by itself.
7. **Save**.

Suggested routines:

| Say "Alexa, …" | Scene to run |
|---|---|
| show the weather | Show weather |
| show what's playing | Show Now Playing |
| show the clock | Show clock |
| show the cameras | Show cameras |
| show my calendar | Show calendar |
| show the photos | Show photos |
| go home | Show home |
| turn off the screen | Turn off tablet screen |

A new routine can take a minute before it works.

## 9. Test everything

1. Stand next to one Echo with its tablet's screen on and say *"Alexa, show the weather"*. That tablet switches to Weather and the other tablet does not change.
2. Turn the tablet's screen off and say it again. The screen turns on and Weather opens within a few seconds.
3. Say *"Alexa, turn off the screen"*. The screen goes off within about 5 seconds.
4. Play music on that Echo. The tablet shows Now Playing. Stop the music and after 2 minutes it goes back to the overview.
5. Leave a tablet off overnight and try again in the morning. It should still wake on the first try.

If a step fails, open the script or automation and check its **Traces** to see where it stopped.

## Wake the tablets when the doorbell rings

Homie shows the doorbell camera full screen when the doorbell entity chosen in Setup → Dashboards → Cameras → Doorbell rings. A tablet whose screen is off cannot hear the ring, so let Home Assistant turn the screens on: once a tablet wakes, Homie sees that the bell rang (within the last minute) and opens the camera by itself.

```yaml
alias: Doorbell - wake the tablets
description: Turn the tablet screens on when someone rings, so Homie can show the doorbell camera.
triggers:
  - trigger: state
    entity_id: event.front_door_doorbell   # your doorbell entity
    not_from: unavailable                  # not when the doorbell comes back online
    not_to: [unavailable, unknown]         # and not when it goes offline
actions:
  - action: notify.mobile_app_living_room_tablet
    data:
      message: command_screen_on
      data:
        ttl: 0
        priority: high
  - action: notify.mobile_app_office_tablet
    data:
      message: command_screen_on
      data:
        ttl: 0
        priority: high
mode: single
```

- For a doorbell that is a binary sensor, use `to: "on"` instead of the `not_from` and `not_to` lines.
- A tablet whose screen is already on shows the camera at once; this automation changes nothing for it.
- To wake only the tablet near the door, keep just that tablet's action.

## Only one tablet, or no Echo

Without Alexa Media Player you cannot find the Echo you spoke to, so name the tablet in the script instead. This script wakes the office tablet if needed and opens a screen:

```yaml
alias: Office tablet - Show screen
fields:
  screen:
    description: Homie screen name, for example nowplaying, clock or weather
    example: clock
sequence:
  - if:
      - condition: state
        entity_id: binary_sensor.office_tablet_interactive
        state: "off"
    then:
      - action: notify.mobile_app_office_tablet
        data:
          message: command_screen_on
          data:
            ttl: 0
            priority: high
      - wait_for_trigger:
          - trigger: event
            event_type: homie_dashboard_ready
            event_data:
              device: office
        timeout: "00:00:12"
        continue_on_timeout: true
      - delay:
          milliseconds: 500
  - event: homie_dashboard_show_screen
    event_data:
      screen: "{{ screen }}"
      device: office
mode: queued
```

Call it from any automation, for example when any media player starts playing:

```yaml
actions:
  - action: script.office_tablet_show_screen
    data:
      screen: nowplaying
```

If the tablet's screen is always on, you only need the event:

```yaml
- event: homie_dashboard_show_screen
  event_data:
    screen: clock
    device: office   # optional: leave out to switch every tablet
```

## How it works

Two Home Assistant events do the work:

| Event | Sent by | Data | What it does |
|---|---|---|---|
| `homie_dashboard_show_screen` | Your scripts and automations | `screen` (required), `device` (optional) | The Homie that is open switches to that screen. With `device`, only the tablet with that Device name reacts; without it, every tablet does. A tablet with no Device name ignores events that name a device. |
| `homie_dashboard_ready` | Homie | `device` | Sent every time Homie connects or the screen wakes up, so a script that wakes a tablet can wait until Homie is listening instead of guessing. |

If a request arrives while the tablet's screen is off, Homie opens the screen as soon as it wakes, but only within a minute, so an old request never pops up later.

## Troubleshooting

| Problem | Fix |
|---|---|
| Nothing happens when you fire the event | Check that the account signed in on the tablet is an administrator, that Homie is open in the Companion app, and that `device` matches the tablet's Device name, in lower case (or leave `device` out). |
| The tablet does not wake after a night off | Add `ttl: 0` and `priority: high` to every notification command, and turn off battery optimisation for the Home Assistant app. |
| The screen wakes but stays on the overview | The script must wait for `homie_dashboard_ready` before sending the screen, as in step 4. Check the script's **Traces** to see whether the wait timed out. If it always times out, check that the Device name in Homie matches `device` in `rooms`. |
| The wrong tablet reacts to Alexa | Check the `echo` names in `rooms`. In **Developer tools → States**, the Echo you just spoke to should have `last_called: true`. If not, check Alexa Media Player. |
| Alexa says the device is not responding | Run the script in Home Assistant to check that it works, then say *"Alexa, discover devices"* again. |
| A scene is missing in the Alexa routine | Check that the script is exposed to Alexa (step 7) and discover devices again. |
| Screen off does nothing | Allow the **Modify system settings** permission for the Home Assistant app on the tablet. |
| The doorbell camera does not come up when the tablet's screen is off | Add the automation in [Wake the tablets when the doorbell rings](#wake-the-tablets-when-the-doorbell-rings): a tablet with its screen off cannot hear the ring. |
| The screen stays on after the music stops | That is expected: the automation only switches screens. Add **Turn off tablet screen** to the `stopped` branch if you want it off. |
