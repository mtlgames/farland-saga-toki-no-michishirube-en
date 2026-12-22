# Contact sheet of the final frames of tried scenes (try.sh): tools/debug/sheet.sh "SCENE .." -> work/qa/warp/sheet.png
files=""
for s in $1; do files="$files work/qa/warp/$s/final.png"; done
python -X utf8 tools/sk.py sheet.py $files --div 1 --cols "${2:-4}" --max 12 --out work/qa/warp/sheet.png > /dev/null
