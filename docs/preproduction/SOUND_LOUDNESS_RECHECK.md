# Integrated loudness and true-peak recheck

Measured locally using FFmpeg's loudnorm input statistics. No audio files were
changed. These are private technical measurements. Listening approval remains
pending.

| File | Integrated LUFS | True peak dBTP | LRA LU |
| --- | ---: | ---: | ---: |
| wonder.wav | -14.56 | -3.35 | 1.10 |
| discovery.wav | -15.01 | -3.35 | 0.70 |
| reflection.wav | -15.20 | -3.35 | 0.80 |
| tension.wav | -14.11 | -3.35 | 1.10 |
| mystery.wav | -15.02 | -3.35 | 1.00 |
| arrival.wav | -15.16 | -3.35 | 0.90 |
| resolve.wav | -14.32 | -3.35 | 1.00 |
| stark-awakening.wav | -13.94 | -3.35 | 0.80 |
| cave-resolve.wav | -15.29 | -3.35 | 1.30 |
| public-reveal.wav | -14.06 | -3.35 | 0.40 |
| karachi-arrival.wav | -14.89 | -3.35 | 1.10 |
| transition.wav | -14.88 | -3.35 | 1.10 |
| w1.m4a | -15.02 | -3.35 | 1.90 |
| w40.5.m4a | -14.93 | -3.33 | 2.20 |
| w51.3.m4a | -14.82 | -3.33 | 2.90 |
| w79.1.m4a | -15.26 | -3.33 | 2.30 |
| what3.8.m4a | -15.20 | -3.33 | 1.90 |

## Reproduction

Run from the production directory with FFmpeg on PATH. Read `input_i`,
`input_tp` and `input_lra` from the JSON emitted to stderr for each file.

```sh
for file in docs/preproduction/cinematic-audio/*.wav; do
  case "$file" in
    *-pad.wav|*-keys.wav|*-pulse.wav) continue ;;
  esac
  ffmpeg -hide_banner -nostats -i "$file" -map 0:a:0 \
    -af 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json' -f null -
done
for id in w1 w40.5 w51.3 w79.1 what3.8; do
  ffmpeg -hide_banner -nostats -i "docs/preproduction/cinematic-reels/$id.m4a" \
    -map 0:a:0 -af 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json' -f null -
done
```

Only the input measurements were used. The requested normalization target
does not imply a delivery standard or a change to the source files. The five
reels are a bounded sample of 205. Short track duration limits interpretation
of LRA. These measurements cannot establish musical suitability, scene timing,
listening comfort or balance on a visitor device. No listening review was
performed.
