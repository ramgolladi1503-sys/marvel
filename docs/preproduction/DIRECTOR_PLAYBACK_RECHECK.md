# Director playback recheck

Static review of the current working copy of `cinematic/director.js`, including
its uncommitted dissolve changes. Findings below are code-path findings.
Browser timing and audio-device behavior have not been independently reproduced.

## Findings

1. **Stale audio completion can affect a later shot.** In `playRail` lines
   160–163 the play-promise handlers check the run token, which stays constant
   across shots. If a completion arrives after a shot advances, its callback
   can ramp the old element and clear the shared fade interval for the current
   element. The rejection handler can also update an obsolete status node.
   Check both the run token and the active scene and audio element before
   changing playback state. Browser media normally rejects a pending play
   when paused, so test delayed fulfillment and rejection explicitly.

2. **The shot clock starts before audio is ready.** Lines 161–176 schedule
   reveal, movement and fade immediately after requesting playback. Slow or
   rejected audio can leave the visual sequence ahead of the score or silent.
   Choose an explicit timeout and a visible silent fallback or wait for
   playback readiness before starting the shot clock. Test delayed media and
   rejected play promises.

3. **Dissolve timeout does not cancel every completion path.** Lines 18–29
   clear the prior image handlers on timeout but leave the next image's load
   listener and no expired flag. A later load can still call `start` and
   launch a dissolve after the configured timeout. The same callback can run
   after the next still has been replaced by a motion video. Check an expired
   flag, remove both listeners on timeout or cancellation, and confirm the
   next element still belongs to the stage before starting.

4. **The incoming image can appear before the dissolve is ready.** Rendering
   replaces the stage before `dissolveFrom` has loaded both images. A slow
   image can cause a blank or an abrupt change before the overlay appears.
   Preload both frames with a bounded timeout and use an explicit cut fallback.
   Test cold-cache and failed-image loads with reduced motion enabled and off.

5. **Optional brief loading interrupts a running preview.** The asynchronous
   visual-brief fetch calls `render()` when it finishes. That increments the
   run token and stops the current preview without setting a stopped status
   on the new controls. Defer the refresh during playback or update only the
   brief section. Test a delayed brief response while a recap is playing.

## Existing checks and limits

The current browser smoke tests cover opt-in effects, basic start and stop,
and reduced-motion behavior. They do not establish delayed promise handling,
strict dissolve timeout or mid-preview optional-fetch behavior. No audio
listening or production approval is claimed.
