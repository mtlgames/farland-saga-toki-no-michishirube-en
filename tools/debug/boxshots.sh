# Shots of every text box on the marker disc, for docs/boxes.tsv: bash tools/debug/boxshots.sh -> work/qa/shots/box_<group>.png
set -e
warp=work/qa/warp
shots="dialogue:msg_1001_1006/m01002 name:msg_1001_1006/m01003 stat:menu_equipment_info user:menu_equipment_info
itemdesc:menu_equipment_info spell:menu_skills spelldesc:menu_skills unitclass:menu_skills status:menu_skills
name_wa:fight_learn unit:enemy_hover unitdesc:enemy_text item:shop_arms day:day_17 stage:menu_load save:menu_load"
scenes=$(for s in $shots; do s=${s#*:}; echo "${s%/*}"; done | sort -u)
for s in $scenes; do rm -f "$warp/$s"/*.png; done
ROM=build/marker.cue bash tools/debug/try.sh 9000 "$(echo $scenes)"
mkdir -p work/qa/shots
for s in $shots; do
  from=${s#*:}
  case $from in */*) ;; *) from=$from/final ;; esac
  cp "$warp/$from.png" "work/qa/shots/box_${s%%:*}.png"
done
