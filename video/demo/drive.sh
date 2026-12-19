#!/bin/bash
# Plays a demo scene: types each command like a person, then really runs it as that user on slurm-master.
# Scene file lines:  user|command     or   #pause N   or   #wait <shell test>   (wait silently until true)
# Runs on slurm-master as vagrant (sudo).
scene="$1"
G=$'\e[1;32m'; B=$'\e[1;34m'; R=$'\e[0m'; D=$'\e[2m'
type_out() { local s="$1" i; for ((i=0;i<${#s};i++)); do printf '%s' "${s:i:1}"; sleep 0.0$((RANDOM%4+3)); done; }
clear
while IFS= read -r line || [[ -n $line ]]; do
  [[ -z $line ]] && continue
  case "$line" in
    "#pause "*) sleep "${line#\#pause }"; continue ;;
    "#wait "*)  for i in $(seq 1 300); do bash -c "${line#\#wait }" && break; sleep 1; done; continue ;;
    "#clear")   sleep 0.4; clear; continue ;;
    "#note "*)  printf '%s# %s%s\n' "$D" "${line#\#note }" "$R"; sleep 1.2; continue ;;
  esac
  user="${line%%|*}"; cmd="${line#*|}"
  dir="/shared/$user"; [[ $user == vagrant ]] && dir="~"
  printf '%s%s@slurm-master%s:%s%s%s$ ' "$G" "$user" "$R" "$B" "${dir/#\/shared\/$user/\/shared\/$user}" "$R"
  sleep 0.5; type_out "$cmd"; sleep 0.35; printf '\n'
  if [[ $user == vagrant ]]; then bash -c "$cmd" </dev/null; else sudo -iu "$user" bash -c "cd /shared/$user && $cmd" </dev/null; fi
  sleep 1.6
done < "$scene"
printf "%s%s@slurm-master%s:%s/shared/%s%s$ " "$G" "${user:-ahmed}" "$R" "$B" "${user:-ahmed}" "$R"; sleep 2
