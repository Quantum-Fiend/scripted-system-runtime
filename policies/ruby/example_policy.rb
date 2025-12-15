# example_policy.rb
# Declarative System Policy Definition
# Type: Security & Compliance
# Priority: High

policy "production_hardening" do
  meta do
    author "SecOps Team"
    version "1.2.0"
    description "Enforces strict process and network isolation for production nodes."
  end

  # =========================================================================
  # Process Execution Rules
  # =========================================================================
  
  # Rule: Forbid Node.js from running in background (often implies shell injection)
  forbid process: "node" do
    condition :execution_mode, :eq, :background
    action :kill
    alert severity: :critical, message: "Blocked background Node.js execution"
  end

  # Rule: Limit resource consumption for transcoding jobs
  limit resource: :cpu, to: "80%" do
    match name: /^transcode_worker.*/
    action :throttle
  end

  # =========================================================================
  # Network Security Rules
  # =========================================================================

  # Rule: No outbound connections on SMTP ports unless from the mail daemon
  deny network: :outbound do
    port 25, 465, 587
    protocol :tcp
    unless_process "postfix", "exim"
    action :block_packet
  end

  # =========================================================================
  # Event Hooks (Lua Callback Binding)
  # =========================================================================
  
  on_violation do |event|
    # This block is marshaled to Lua
    log_audit_event(event)
    snapshot_process_memory(event.pid) if event.severity == :critical
  end
end
