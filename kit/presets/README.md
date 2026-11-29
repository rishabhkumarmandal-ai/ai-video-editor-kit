# ffmpeg Presets — proven values from the Gpt.mov edit

Each preset is a reusable filter string. `@t` marks a time-conditional
`enable='between(t,S,E)'` you fill per clip. All values were verified on
the real footage, not guesses.

## grade_midnight  (talking-head clips only)
Cool moody shadows + a touch of contrast/saturation.
```
eq=contrast=1.15:saturation=1.05,colorbalance=rs=0.04:gs=-0.04:bs=0.08
```
Apply with `enable='between(t,HEAD_START,HEAD_END)'` so screens stay neutral.

## sharpen_screen  (PC / screen-recording clips only)
Crisp clarity for DevTools, terminals, URLs.
```
unsharp=5:5:1.0:3:3:0.5
```
Apply with `enable='between(t,SCR_START,SCR_END)'`.

## denoise_voice  (audio chain, run on the raw track -> 16k mono, then mux)
High-pass rumble, FFT denoise, limiter, broadcast loudness.
```
highpass=f=80,
afftdn=nr=18:tn=true:rf=-36,
alimiter=limit=0.95,
loudnorm=I=-14:TP=-1.5:LRA=11
```
Output is mono 44.1k (or keep 16k for whisper, re-upsample to 44.1k on mux).

## logo_remove  (cover a watermark / CapCut logo with a filled box)
Position is per-clip; measure on a full-res corner crop first.
```
drawbox=x=0:y=1180:w=120:h=100:color=black:t=fill
```
Add `enable='between(t,S,E)'` so the box only shows while the logo is on screen.

## loudness targets (verification)
Integrated -14 to -15 LUFS, true-peak <= -1.5 dBTP, LRA ~3-11.
Check with:
```
ffmpeg -i in.mp4 -af ebur128=peak=true -f null - 2>&1 | tail
```
