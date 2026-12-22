# Try scenes in parallel: tools/debug/try.sh FRAMES "SCENE .." [extra emu.py args]; logs and shots in work/qa/warp/<scene>
frames=$1; scenes=$2; shift 2
for s in $scenes; do
  (
    mkdir -p work/qa/warp
    python -X utf8 tools/sk.py emu.py "${ROM:-rom/Farland Saga - Toki no Michishirube (Japan).cue}" --out "work/qa/warp/$s" \
      --script tools/debug/warp.lua --var "SCENE='$s'" --frames "$frames" "$@" > "work/qa/warp/$s.out" 2>&1
    echo "$s exit $? $(grep -E 'SCENE_|WARP|ARMED' "work/qa/warp/$s/log.txt" | tail -1)"
  ) &
done
wait
