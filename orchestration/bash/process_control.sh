#!/bin/bash
# process_control.sh - Low-level process manipulation

ACTION=$1
TARGET_PID=$2

function log() {
    echo "[Bash-Orchestrator] $1"
}

if [ -z "$ACTION" ]; then
    echo "Usage: $0 {inspect|kill|freeze|thaw} [PID]"
    exit 1
fi

case "$ACTION" in
    inspect)
        log "Inspecting PID $TARGET_PID..."
        if [ -d "/proc/$TARGET_PID" ]; then
            cat /proc/$TARGET_PID/status | grep -E "Name|State|VmRSS|Uid"
        else
            log "PID $TARGET_PID not found."
        fi
        ;;
    kill)
        log "Forcing termination of PID $TARGET_PID..."
        kill -9 $TARGET_PID
        ;;
    freeze)
        log "Suspending PID $TARGET_PID..."
        kill -SIGSTOP $TARGET_PID
        ;;
    thaw)
        log "Resuming PID $TARGET_PID..."
        kill -SIGCONT $TARGET_PID
        ;;
    *)
        echo "Unknown action: $ACTION"
        exit 1
        ;;
esac
