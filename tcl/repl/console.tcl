# console.tcl - Interactive Runtime Console
# Enables a REPL to interact with the running system engine

puts "Scripted System Runtime - Interactive Console (Tcl)"
puts "---------------------------------------------------"
puts "Connecting to Runtime Engine..."
after 500 ;# Simulate connection delay

set connected 1
puts "Connected."

proc help {} {
    puts "Available Commands:"
    puts "  status          - Show runtime engine status"
    puts "  policies        - List active policies"
    puts "  inject <fault>  - Inject a system fault (e.g., 'network_lag')"
    puts "  exit            - Disconnect"
}

proc status {} {
    puts "Runtime Status: RUNNING"
    puts "Uptime: 4m 32s"
    puts "Active Hooks: eBPF(3), Asm(2)"
}

proc policies {} {
    puts "Loaded Policies:"
    puts "  1. secure_compute [ACTIVE]"
    puts "  2. dev_environment [DISABLED]"
}

proc inject {fault} {
    puts ">> INJECTING FAULT: $fault"
    puts ">> ...."
    puts ">> Fault Active. Monitor system logs for impact."
}

# Simple REPL Loop
while {$connected} {
    puts -nonewline "runtime> "
    flush stdout
    gets stdin line
    
    set cmd [lindex $line 0]
    set args [lrange $line 1 end]
    
    if {$cmd eq "exit"} {
        set connected 0
        puts "Disconnecting..."
    } elseif {$cmd eq "status"} {
        status
    } elseif {$cmd eq "policies"} {
        policies
    } elseif {$cmd eq "inject"} {
        inject $args
    } elseif {$cmd eq "help"} {
        help
    } elseif {$cmd ne ""} {
        puts "Unknown command: $cmd"
    }
}
