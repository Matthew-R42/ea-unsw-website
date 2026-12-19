#!/bin/sh
# Makes the phone-sized copies of the portrait posters (480px wide) that the events noticeboard and the Intro Program books use.
# Run after adding or changing a poster in assets/events/a4/ (needs ffmpeg):  tools/small_posters.sh
cd "$(dirname "$0")/../assets/events/a4" || exit 1
mkdir -p small
for f in *.webp; do
  [ "small/$f" -nt "$f" ] || ffmpeg -nostdin -loglevel error -y -i "$f" -vf "scale=480:-2:flags=lanczos" -c:v libwebp -quality 82 -frames:v 1 "small/$f"
done
