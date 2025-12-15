#!/usr/bin/awk -f
# log_stream.awk - Real-time System Log Aggregator
# Usage: tail -f system.log | awk -f log_stream.awk

BEGIN {
    print "[-] Scripted Runtime Log Stream Active..."
    print "[-] Waiting for events..."
    FS = " "
    ProcessCount = 0
    ViolationCount = 0
}

# Match Process Start Events
# Format: [TIMESTAMP] [INFO] Process Started: PID (Name)
/Process Started/ {
    ProcessCount++
    PID = $5
    Name = $6
    gsub(/[()]/, "", Name) # Remove parens
    
    printf "\r[+] Process Spawned: %-15s (PID: %s) | Total: %d", Name, PID, ProcessCount
}

# Match Policy Violations
# Format: [TIMESTAMP] [Policy] VIOLATION DETECTED: ...
/VIOLATION/ {
    ViolationCount++
    print "\n[!] ALERT: Policy Violation Detected! " substr($0, index($0, "VIOLATION"))
    print "    -> Triggering immediate remediation..."
}

# Match Heartbeats
/Heartbeat/ {
    printf "\n[*] System Heartbeat Received. Active Traces.\n"
}

END {
    print "\n[-] Stream Closed."
    print "[-] Summary:"
    print "    Processes:  " ProcessCount
    print "    Violations: " ViolationCount
}
