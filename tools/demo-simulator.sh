#!/usr/bin/env bash
# Switch the live IoT simulator and receiver on or off so nothing runs (or bills) between demos.
#
#   tools/demo-simulator.sh status     show each job's schedule and latest execution
#   tools/demo-simulator.sh off        park both jobs on a schedule that never fires
#   tools/demo-simulator.sh on         restore the schedules saved by `off`
#   tools/demo-simulator.sh run        start the simulator once now (needs `on` for the schedule)
#
# Container Apps jobs have no disable switch, so `off` replaces the cron with 30 February, which
# never occurs, and saves the previous cron in the job tag zf-paused-cron. `on` reads that tag back;
# without it the defaults below apply. Running executions finish on their own (the replica timeout
# is short). Apps and application data are not touched.
# Environment: ZF_RESOURCE_GROUP (default ama), ZF_SIMULATOR_JOB, ZF_RECEIVER_JOB. Needs `az login`.
set -euo pipefail

rg=${ZF_RESOURCE_GROUP:-ama}
sim=${ZF_SIMULATOR_JOB:-job-live-simulator}
rcv=${ZF_RECEIVER_JOB:-job-live-receiver}
never="0 0 30 2 *"
default_sim="*/5 * * * *"
default_rcv="*/30 * * * *"

usage() { sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-2}"; }

cron_of() {
  az containerapp job show -g "$rg" -n "$1" -o tsv \
    --query "properties.configuration.scheduleTriggerConfig.cronExpression"
}

park() {
  local job=$1 cur
  cur=$(cron_of "$job")
  if [ "$cur" = "$never" ]; then echo "already off  $job"; return; fi
  az tag update --resource-id "$(az containerapp job show -g "$rg" -n "$job" --query id -o tsv)" \
    --operation Merge --tags "zf-paused-cron=${cur// /_}" -o none
  az containerapp job update -g "$rg" -n "$job" --cron-expression "$never" -o none
  echo "off          $job (saved cron: $cur)"
}

restore() {
  local job=$1 fallback=$2 saved
  saved=$(az containerapp job show -g "$rg" -n "$job" --query "tags.\"zf-paused-cron\"" -o tsv 2>/dev/null || true)
  saved=${saved//_/ }
  { [ -n "$saved" ] && [ "$saved" != "None" ]; } || saved=$fallback
  az containerapp job update -g "$rg" -n "$job" --cron-expression "$saved" -o none
  echo "on           $job (cron: $saved)"
}

[ $# -ge 1 ] || usage
case "$1" in
  status)
    for job in "$sim" "$rcv"; do
      state=on
      [ "$(cron_of "$job")" = "$never" ] && state=off
      printf '%-24s %-4s cron="%s"\n' "$job" "$state" "$(cron_of "$job")"
      az containerapp job execution list -g "$rg" -n "$job" -o tsv \
        --query "[0].[name,properties.status,properties.startTime]" | sed 's/^/    latest: /'
    done
    ;;
  off) park "$sim"; park "$rcv" ;;
  on) restore "$sim" "$default_sim"; restore "$rcv" "$default_rcv" ;;
  run) az containerapp job start -g "$rg" -n "$sim" --query name -o tsv ;;
  -h | --help) usage 0 ;;
  *) usage ;;
esac
