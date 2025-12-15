# System Demo Walkthrough

This guide walks you through a complete lifecycle of the **scripted-system-runtime**: initialization, policy enforcement, fault injection, and analysis.

## 1. Initialization
First, we verify the environment and start the core engine.

```powershell
./setup_env.ps1
```

Start the runtime engine:
```bash
lua lua/runtime.lua
```
*Output: The engine initializes, loads the `secure_compute` policy, and begins the event loop.*

## 2. Live Monitoring (Orchestration)
In a separate terminal, we attach the AWK stream processor to the runtime logs to see events in real-time.

```bash
# Simulating a log stream
tail -f runtime.log | awk -f orchestration/awk/log_stream.awk
```

*Observation: You will see "Heartbeat" messages and random "Process Spawned" events appearing.*

## 3. Detecting a Policy Violation
The runtime simulation automatically triggers a "Malware Simulation" event (defined in `lua/engine/core.lua`). Use the AWK monitor to watch for the reaction.

**Event**: `process_start { name="malware_sim" }`
**Reaction**:
1.  **Lua Engine**: Detects `malware_sim`.
2.  **Policy Engine**: Matches "Forbid Background Process" rule.
3.  **Orchestrator**: Executes `process_control.sh kill <PID>`.

**Log Output**:
```
[Policy] VIOLATION DETECTED: Killing process 9999
```

## 4. Interactive Control (Tcl)
Connect to the runtime using the Tcl console to manually inject a fault.

```bash
tclsh tcl/repl/console.tcl
```

Inside the console:
```tcl
runtime> status
Runtime Status: RUNNING
Active Hooks: eBPF(3)

runtime> inject memory_leak
>> INJECTING FAULT: memory_leak
>> Fault Active. Monitor system logs for impact.
```

## 5. Formal Verification (Scheme)
Before deploying a new policy, we verify it against the formal model.

```bash
guile policies/scheme/safety_model.scm
```
*Output: `[Formal-Model] Verification Passed: All invariants hold.`*

## 6. Post-Mortem Analysis (Python)
After the session, analyze the trace logs to visualize the impact of the fault injection.

```bash
python python/analysis/trace_analyzer.py logs/session_trace.log
```

---

This walkthrough demonstrates the circular flow of **Observation -> Interpretation -> Decision -> Action**, all controlled via scripts.
