#!/bin/bash
# Types each command, then runs it for real on the host, from ansible/.
cd /home/abid/Documents/Corex/ansible
G=$'\e[1;32m'; B=$'\e[1;34m'; R=$'\e[0m'; D=$'\e[2m'
type_out() { local s="$1" i; for ((i=0;i<${#s};i++)); do printf '%s' "${s:i:1}"; sleep 0.0$((RANDOM%4+3)); done; }
run() { printf '%sabid@host%s:%s~/Corex/ansible%s$ ' "$G" "$R" "$B" "$R"; sleep 0.5; type_out "$1"; sleep 0.35; printf '\n'; bash -c "$1" </dev/null; sleep 1.6; }
note() { printf '%s# %s%s\n' "$D" "$1" "$R"; sleep 1.2; }
clear
note "Ansible reaches the 3 VMs"
run "ansible cluster -m ping -o"
run "ansible slurm-master -a sinfo"
note "run the whole playbook again: nothing should change"
run "ansible-playbook site.yml | tail -6"
printf '%sabid@host%s:%s~/Corex/ansible%s$ ' "$G" "$R" "$B" "$R"; sleep 2
