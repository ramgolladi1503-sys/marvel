# Independent sound QA recheck

Private technical review only. Listening and founder approval remain pending.

## Cue linkage

- Compared the event ID sets in the cinematic source index, story-cut score
  cues and foley scene cues. All 2,139 IDs matched.
- Verified each score cue SHA256 against its referenced file. Checked every
  foley cue name and path against the foley manifest, then verified the six
  foley file hashes.
- Checked the presence of all 205 score reels and verified their cue event IDs
  and track filenames against the source-linked score cues.

## Measured audio

Read all 12 score mixes and six foley WAVs as signed 16-bit PCM. All were
stereo, 44.1 kHz, non-silent and had zero samples at or beyond 32767/32768
full scale. Score mix sample peaks were -3.35 dBFS. Foley sample peaks ranged
from -18.42 to -13.15 dBFS.

Used ffprobe on five reels and two motion clips. The reels contained AAC stereo
at 44.1 kHz. The clips contained H.264 video and AAC stereo at 44.1 kHz.
FFmpeg volume detection gave these decoded sample-level estimates.

| File | Mean | Peak |
| --- | --- | --- |
| w1.m4a | -16.7 dB | -3.4 dB |
| w40.5.m4a | -16.9 dB | -3.3 dB |
| w51.3.m4a | -16.6 dB | -3.3 dB |
| w79.1.m4a | -17.2 dB | -3.3 dB |
| what3.8.m4a | -17.1 dB | -3.3 dB |
| w39.1-1.mp4 | -20.4 dB | -7.1 dB |
| w42.4-s1.mp4 | -21.5 dB | -7.5 dB |

## Limits and next review

No listening review was performed. The encoded sample covers seven files and
does not establish the quality of every reel or clip. Sample peaks do not
establish true peaks, integrated loudness, musical suitability, dialogue
intelligibility or playback balance on visitor devices. Review the score,
foley timing and scene transitions by ear before any release decision.
The cue mapping includes neutral fallbacks and remains a proposal.
