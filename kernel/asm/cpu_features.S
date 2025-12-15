# cpu_features.S
# Detects supported hardware features for the runtime (e.g., AVX, VMX)
# Used to enable/disable specialized instrumentation paths.

.global check_cpu_features
.text

check_cpu_features:
    push %rbx
    
    # CPUID Function 1: Processor Info and Feature Bits
    mov $1, %rax
    cpuid
    
    # Result is now in ECX and EDX
    # Move to RAX to return generic bitmask (simplified)
    mov %rcx, %rax
    
    pop %rbx
    ret
