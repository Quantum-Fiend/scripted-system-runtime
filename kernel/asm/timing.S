# timing.S
# High-precision timing probe using RDTSC

.global read_cpu_cycles
.text

read_cpu_cycles:
    # Serialize pipeline (optional but recommended for precision)
    mfence
    lfence
    
    # Read Time-Stamp Counter
    # Result in EDX:EAX
    rdtsc
    
    # Shift EDX to high 32 bits of RAX for 64-bit result
    shl $32, %rdx
    or %rdx, %rax
    
    ret
