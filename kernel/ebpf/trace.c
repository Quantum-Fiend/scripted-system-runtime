// trace.c
// eBPF Kernel Trace Program
// Part of scripted-system-runtime
//
// Hooks into system calls to provide the user-space runtime with a stream
// of execution events.

#include <linux/kconfig.h>
#include <linux/bpf.h>
#include <linux/ptrace.h>
#include <linux/sched.h>
#include <linux/version.h>
#include "bpf_helpers.h" // Hypothetical helper include

// -----------------------------------------------------------------------------
// BPF Maps
// -----------------------------------------------------------------------------

// Perf Event Array for sending events to User Space (Go/Lua)
struct bpf_map_def __attribute__((section("maps"), used)) events = {
    .type = BPF_MAP_TYPE_PERF_EVENT_ARRAY,
    .key_size = sizeof(int),
    .value_size = sizeof(u32),
    .max_entries = 1024,
};

// Filter Map (Updated by runtime to whitelist/blacklist PIDs)
struct bpf_map_def __attribute__((section("maps"), used)) pid_filter = {
    .type = BPF_MAP_TYPE_HASH,
    .key_size = sizeof(u32),
    .value_size = sizeof(u8),
    .max_entries = 1024,
};

// -----------------------------------------------------------------------------
// Event Structure
// -----------------------------------------------------------------------------

struct sys_event_t {
    u64 ts;         // Timestamp
    u32 pid;        // Process ID
    u32 uid;        // User ID
    char comm[16];  // Command Name
    u32 syscall_id; // Syscall Number
};

// -----------------------------------------------------------------------------
// Hooks
// -----------------------------------------------------------------------------

// Tracepoint: Enter Syscall
__attribute__((section("tracepoint/raw_syscalls/sys_enter"), used))
int sys_enter(struct bpf_raw_tracepoint_args *ctx) {
    u64 id = ctx->args[1];
    u32 pid = bpf_get_current_pid_tgid() >> 32;
    u32 uid = bpf_get_current_uid_gid();

    // 1. Filter Check (Early Return)
    u8 *allowed = bpf_map_lookup_elem(&pid_filter, &pid);
    if (allowed && *allowed == 0) {
        return 0; // Filtered out
    }

    // 2. Prepare Event
    struct sys_event_t event = {};
    event.ts = bpf_ktime_get_ns();
    event.pid = pid;
    event.uid = uid;
    event.syscall_id = (u32)id;
    bpf_get_current_comm(&event.comm, sizeof(event.comm));

    // 3. Emit to User Space
    bpf_perf_event_output(ctx, &events, BPF_F_CURRENT_CPU, &event, sizeof(event));

    return 0;
}

char _license[] __attribute__((section("license"), used)) = "GPL";
