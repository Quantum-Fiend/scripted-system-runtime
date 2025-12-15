# Scripted System Runtime: Technical Design Document

## 1. Fundamental Concept

**scripted-system-runtime** is a runtime layer that sits above the operating system but below applications, enabling the OS itself to be observed, controlled, and modified at runtime using scripts. Instead of building applications that run on the OS, this project builds a programmable control plane for the OS.

The operating system becomes:
*   An execution environment
*   A stream of events
*   A set of enforceable invariants
*   A controllable state machine

All of this is driven primarily by interpreted and scripting languages, not compiled frameworks.

## 2. The Core Idea: Scripts as a Runtime

Most systems use scripts to automate tasks, configure tools, or glue components. This project treats scripts as:
*   **Runtime Logic**
*   **Policy Engines**
*   **Behavioral Definitions**

The system is always running. Scripts are loaded, executed, reloaded, and replaced **without restarting the runtime**.

## 3. Runtime Functions

At runtime, the system continuously performs four functions:
1.  **Observe**: Seeing the OS in real time (Process creation, Syscalls, Network, CPU/Memory).
2.  **Interpret**: Turning signals into meaning (Aggregation, Correlation, Pattern Detection).
3.  **Decide**: Policies as executable logic (Security rules, Resource constraints).
4.  **Act**: Modifying the system in real time (Kill/Pause processes, Throttle resources, Inject faults).

## 4. Architecture Implementation

### Observation Layer
*   **eBPF**: Attaches to kernel tracepoints and syscalls.
*   **Assembly**: Probes capture precise timing and CPU state.
*   **Bash/PowerShell**: Inspect `/proc`, ETW, and OS metadata.
*   **AWK**: Processes live event streams.

### Interpretation Layer
*   **Lua**: Real-time interpretation and event routing.
*   **Python**: Deeper analysis, statistics, offline reasoning.
*   **Scheme**: Reference semantics for correctness reasoning.

### Decision Layer
Decisions are driven by explicit, human-readable policies that are versioned, reloadable, and enforced live.
*   **Ruby**: Declarative, readable policies.
*   **Scheme**: Formal, precise definitions.

### Action Layer
When a policy is triggered, the runtime acts immediately through:
*   **Bash** (Unix)
*   **PowerShell** (Windows)
*   **Assembly Stubs** (Edge cases)

## 5. Key Characteristics

### Determinism and Reproducibility
A critical design goal is **repeatability**. Given the same scripts, policies, and inputs, the system produces the same observations, decisions, and outcomes. This enables bug reproduction and controlled OS experiments.

### Hot Reloading
All scripting layers support hot reloading. You can change policies, modify event handling, add instrumentation, or remove logic **without restarting the runtime or the OS**.

### Why Scripting Languages?
Scripting languages provide fast iteration, runtime flexibility, and readable logic.
*   **Performance-critical paths**: Handled by eBPF and Assembly.
*   **Control/Decision logic**: Handled by Scripts.

## 6. Project Goal

This project exists to answer a serious question: **Can we reason about, control, and experiment with operating systems using scripts alone?**

The architecture demonstrates that **Yes — if the architecture is correct.**

## 7. Target Audience
*   Systems Engineers
*   Platform Engineers
*   Runtime Developers
*   OS Learners
*   Low-level Tooling Builders
