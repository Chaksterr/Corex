#!/usr/bin/env bash
# Checks a running Corex cluster. Run it from the repository root after `vagrant up`.
# Exit code 0: every check passed. Exit code 1: at least one failed.
set -u

MASTER_IP=192.168.56.10
pass=0
fail=0

on_master() { vagrant ssh slurm-master -c "$1" 2>/dev/null | tr -d '\r'; }

check() { # check "<name>" "<expected>" "<actual>"
  if [ "$2" = "$3" ]; then
    printf '  PASS  %s\n' "$1"; pass=$((pass + 1))
  else
    printf '  FAIL  %s (expected "%s", got "%s")\n' "$1" "$2" "$3"; fail=$((fail + 1))
  fi
}

echo "Corex verification"

check "2 compute nodes idle in the debug partition" "2" \
  "$(on_master "sinfo -h -N -p debug -t idle -o %N | wc -l")"

check "QOS 'limited' caps a user at 2 running jobs" "limited|2" \
  "$(on_master "sacctmgr -n -P show qos limited format=name,maxjobspu")"

check "teams lab-ai and lab-devops exist in accounting" "2" \
  "$(on_master "sacctmgr -n -P show account format=account | grep -cE '^(lab-ai|lab-devops)$'")"

check "MPI job runs 4 ranks" "4" \
  "$(on_master "sudo -iu ahmed bash -c 'cd /shared/ahmed && sbatch --wait -o verify_mpi.txt /shared/examples/mpi_hello.sh >/dev/null && grep -c \"Hello from rank\" verify_mpi.txt'")"

check "Grafana answers on :3000" "200" \
  "$(curl -s -o /dev/null -w '%{http_code}' "http://$MASTER_IP:3000/api/health")"

portal=$(curl -sk -o /dev/null -w '%{http_code}' "https://$MASTER_IP/")
case "$portal" in 200|302) portal=ok ;; esac
check "Open OnDemand answers on https" "ok" "$portal"

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
