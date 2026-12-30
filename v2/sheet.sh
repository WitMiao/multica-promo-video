#!/bin/zsh
# sheet.sh dir out cols width
cd $1; ffmpeg -v error -y -pattern_type glob -i '*.jpg' -vf "scale=$4:-1,tile=$3x$(( ($(ls *.jpg|wc -l)+$3-1)/$3 )):padding=4" -frames:v 1 $2
