# Scripted System Runtime

<div align="center">

![System Status](https://img.shields.io/badge/System-Runtime-blue?style=for-the-badge&logo=linux)
![Architecture](https://img.shields.io/badge/Control-Scripted-orange?style=for-the-badge&logo=lua)
![Kernel](https://img.shields.io/badge/Kernel-eBPF-red?style=for-the-badge&logo=c)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A programmable control plane for the operating system that replaces compiled binaries with live, hot-reloadable scripts.**

[Overview](#-overview) •
[Architecture](#-architecture) •
[Quick Start](#-quick-start) •
[Documentation](#-documentation) •
[Automation](#-automation)

</div>

---

## 📖 Overview

**scripted-system-runtime** challenges the traditional OS tooling model. Instead of relying on compiled, static binaries for system monitoring and control, it implements a **live, event-driven runtime** entirely in scripting languages.

It sits between the Kernel and User Space, treating the OS as a **programmable state machine**.

### Core Capabilities
*   **Live Introspection**: Trace syscalls, file I/O, and network events in real-time without kernel modules.
*   **Policy as Code**: Define security and resource policies in **Ruby**, enforced by a **Lua** engine.
*   **Scripted Kernel Hooks**: Use **eBPF** and minimal **Assembly** to capture events at the hardware boundary.
*   **Formal Verification**: Validate system invariants using **Scheme** before enforcing them.
*   **CI/CD Automation**: Integrated **n8n** workflows for automated testing and reporting.

---

## 🏗 Architecture

The runtime operates on a strict **Observe-Decide-Act** loop, implemented across four isolated layers:

```mermaid
graph TD
    A[Hardware & Kernel] -->|eBPF / Asm| B(Observation Layer)
    B -->|Events| C{Lua Runtime Engine}
    D[Declarative Policies (Ruby)] -->|Rules| C
    C -->|Action| E[Orchestration (Bash/PowerShell)]
    E -->|Control| A
    C -->|Logs| F[Analysis (Python/AWK)]
```

| Layer | Language | Responsibility |
|-------|----------|----------------|
| **Control** | **Lua** | Event loop, hot-reload, policy evaluation. |
| **Policy** | **Ruby** | Human-readable security & resource rules. |
| **Orchestration** | **Bash/PS1** | Process lifecycle, namespaces, IO control. |
| **Kernel** | **eBPF/C** | Safe, high-performance event tracing. |
| **Verification** | **Scheme** | Formal proof of safety invariants. |

---

## 🚀 Quick Start

### Prerequisites
*   Lua 5.3+
*   Python 3.8+
*   Ruby 2.7+
*   (Optional) Clang/LLVM for eBPF

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Quantum-Fiend/scripted-system-runtime.git
    cd scripted-system-runtime
    ```

2.  **Verify Environment**
    ```powershell
    ./setup_env.ps1
    ```

3.  **Start the Runtime**
    ```bash
    lua lua/runtime.lua
    ```

### Live Demo
In a separate terminal, stream the system logs to see the runtime in action:
```bash
tail -f runtime.log | awk -f orchestration/awk/log_stream.awk
```

---

## 🤖 Automation (n8n)

This repository includes a production-ready **n8n workflow** for continuous integration and automated analysis.

*   **File**: `workflows/n8n_ci_pipeline.json`
*   **Triggers**: GitHub Push / Pull Request
*   **Actions**:
    *   Executes `trace_analyzer.py` on committed logs.
    *   Validates Policy Syntax (`ruby -c`).
    *   Sends a summary report to Discord/Slack.

To use: Import the JSON file into your local [n8n](https://n8n.io/) instance.

---

## 📚 Documentation

*   **[Technical Design](docs/DESIGN.md)**: Deep dive into the runtime's internal architecture.
*   **[Execution Model](docs/execution_model.md)**: How events flow from Kernel to Lua.
*   **[Walkthrough](demos/WALKTHROUGH.md)**: Step-by-step guide to fault injection and analysis.

---

## 🧪 Project Structure

```bash
scripted-system-runtime/
├── lua/              # The "Brain" (Event Loop)
├── orchestration/    # The "Hands" (Bash/PS1)
├── kernel/           # The "Eyes" (eBPF/Asm)
├── policies/         # The "Law" (Ruby/Scheme)
├── analysis/         # Post-mortem tools (Python)
└── workflows/        # Automation (n8n)
```

---

## 📄 License & Attribution

Licensed under the **MIT License**.

> **Note**: This is a research project demonstrating advanced OS control concepts. Use with caution in production environments.
