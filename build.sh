#!/usr/bin/env bash
# Usage: ./build.sh audio|toys|dabdoob|red|yellow|colors|blue|green|blue-wide|green-wide
# Needs: node + playwright (chromium), python3 + numpy scipy soundfile pyworld, ffmpeg with rubberband
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules ] || npm ci --ignore-scripts
P=$(python3 -c "print(2**(2.5/12))")   # raise the voice 2.5 semitones for the bear
mp4(){ ffmpeg -loglevel error -y -framerate 30 -i "$1/f/%05d.jpg" -i "$2" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af loudnorm=I=-15:TP=-1.5,aresample=48000 -c:a aac -b:a 192k -ac 2 -movflags +faststart -t "$4" "$3"; }
pitch(){ ffmpeg -loglevel error -y -i "$1" -af "rubberband=pitch=$P:formant=shifted" -ar 44100 -ac 1 "$2"; }
v2voice(){ ffmpeg -loglevel error -y -i v2/voice.wav -ac 1 -ar 44100 v2/v44.wav; pitch v2/v44.wav v2/vp.wav; rm v2/v44.wav; }
v2audio(){ v2voice; python3 v2/audio.py; python3 v2/mix.py; node build2.js; }
redaudio(){ v2voice; pitch ep1/voice.wav ep1/vp.wav; python3 ep1/gen.py; node ep1/b.js; }
yellowaudio(){ redaudio; pitch ep2/voice.wav ep2/vp.wav; python3 ep2/gen.py; node ep2/b.js; }
colorsaudio(){ yellowaudio; python3 wide/gen.py; node wide/b.js; }
series(){ yellowaudio; python3 song/make.py; pitch series/voice-blue-green.wav series/vp-blue-green.wav; for e in "$@"; do python3 series/gen.py $e; node series/b.js $e; done; }
case "${1:-}" in
  audio) python3 audio.py; node build.js; v2audio; colorsaudio; series 3 4;;
  toys) python3 audio.py; node build.js; node render.js all; mp4 . a.wav toys-short-01.mp4 34;;
  dabdoob) v2audio; node v2/render.js all; mp4 v2 v2/mix.wav dabdoob-01-voice.mp4 38.5;;
  red) redaudio; node ep1/render.js all; mp4 ep1 ep1/mix.wav dabdoob-ep01-red.mp4 111;;
  yellow) yellowaudio; node ep2/render.js all; mp4 ep2 ep2/mix.wav dabdoob-ep02-yellow.mp4 123;;
  colors) colorsaudio; node wide/render.js thumb; node wide/render.js all; mp4 wide wide/mix.wav dabdoob-colors-wide.mp4 219.5;;
  blue) series 3; node series/render.js 3 all; mp4 ep3 ep3/mix.wav dabdoob-ep03-blue.mp4 134;;
  green) series 4; node series/render.js 4 all; mp4 ep4 ep4/mix.wav dabdoob-ep04-green.mp4 134;;
  blue-wide|green-wide) e=3; n=ep03-blue; [ $1 = green-wide ] && { e=4; n=ep04-green; }; yellowaudio; python3 song/make.py; pitch series/voice-blue-green.wav series/vp-blue-green.wav; python3 lesson/gen.py $e; node lesson/b.js $e; node lesson/render.js $e all; mkdir -p lesson/r$e; ln -sfn ../f$e lesson/r$e/f; mp4 lesson/r$e lesson/f$e.wav dabdoob-$n-wide.mp4 $(python3 -c "import wave;w=wave.open('lesson/f$e.wav');print(w.getnframes()/w.getframerate())");;
  *) sed -n 2,3p "$0"; exit 1;;
esac
