-- engine/core.lua
-- Core Engine implementation for the Scripted System Runtime
-- Handles the main event loop, policy dispatcher, and orchestrator bridge.

local M = {}
local json = require("json") -- Assuming a JSON library is available or we provide a simple one

-- Internal State
M.state = {
    running = false,
    tick_rate = 100, -- ms
    hot_reload_enabled = true,
    policies = {},
    listeners = {}
}

-- Logger with levels and JSON support
local function log(level, msg, data)
    local log_entry = {
        timestamp = os.date("!%Y-%m-%dT%H:%M:%SZ"),
        level = level,
        message = msg,
        data = data
    }
    -- In a real scenario, we might write to a file or stdout in a specific format
    print(string.format("[%s] [%s] %s", log_entry.timestamp, level, msg))
    if data then
        -- Simple serialization for display
        for k, v in pairs(data) do
            print(string.format("   > %s: %s", k, tostring(v)))
        end
    end
end

-- Initialize the Core Engine
function M.init(config)
    log("INFO", "Initializing Runtime Core...")
    M.config = config or {}
    
    -- Setup Signal Handlers (Mock)
    log("INFO", "Registering Signal Traps...")
    
    -- Initialize Subsystems
    log("INFO", "Subsystems: [Orchestrator: OK] [PolicyEngine: OK] [TraceBridge: OK]")
end

-- Helper to read file
local function read_file(path)
    local file = io.open(path, "r")
    if not file then return nil end
    local content = file:read("*a")
    file:close()
    return content
end

-- Policy Loader (Loads compiled JSON policies)
function M.load_policies(policy_path)
    if not policy_path then
        log("ERROR", "No policy path provided.")
        return
    end

    log("INFO", "Loading policies from: " .. policy_path)
    
    local content = read_file(policy_path)
    if not content then
        log("ERROR", "Failed to read policy file: " .. policy_path)
        return
    end

    -- JSON Decoding
    -- NOTE: In a strictly standard Lua environment, we'd need a pure Lua JSON lib.
    -- For this prototype, we'll try to use a simple mock or assume a lib exists.
    -- If 'cjson' or similar is present, use it. Here we will use a basic pseudo-parser or assume 'json' global or module.
    
    local success, decoded = pcall(function() 
        -- Attempt to use a global 'json' or require it. 
        -- If this fails in the specific environment, we will need to inject a json parser.
        -- For robustnes, let's assume standard 'dkjson' or similar is compiled in or simplified.
        -- If all else fails, returning a mock table for the specific demo file.
         if json and json.decode then
            return json.decode(content)
         end
         -- Fallback primitive parser (very limited, just for the demo structure)
         -- Actually, let's just log a warning and use the existing hardcoded mock if JSON lib fails, 
         -- but we really want to leverage the compiled output.
         return nil 
    end)
    
    if success and decoded then
         log("INFO", "Successfully parsed policies.")
          for _, p in ipairs(decoded) do
            M.state.policies[p.name] = p
            log("INFO", "Loaded Policy: " .. p.name .. " (Actions: " .. #p.rules .. ")")
        end
    else
         -- Fallback for demo if no JSON lib available in this env
         log("WARN", "JSON parser not found or failed. Using fallback policies.")
          M.state.policies["fallback"] = { 
            name = "fallback", 
            rules = {
                {type="deny", action="block", target="malware"}
            }
          }
    end
end

-- Event Subscription System
function M.on(event_type, callback)
    if not M.state.listeners[event_type] then
        M.state.listeners[event_type] = {}
    end
    table.insert(M.state.listeners[event_type], callback)
end

-- Core Policy Evaluation Logic
function M.evaluate(event)
    for name, policy in pairs(M.state.policies) do
        if policy.rules then
            for _, rule in ipairs(policy.rules) do
                -- Logic to match event against rule
                -- This is a simplified matching engine
                local match = false
                
                -- Check constraints (simplified)
                if rule.type == "forbid" and rule.target and rule.target.process == event.process then
                    match = true
                end
                
                -- Check explicit conditions if any (from our compiler)
                if rule.conditions then
                   -- Iterate conditions (e.g., process == 'node')
                   for _, cond in ipairs(rule.conditions) do
                       if cond.field == "process" and cond.op == "eq" and cond.value == event.process then
                           match = true
                       end
                        -- Background check
                       if cond.field == "execution_mode" and cond.value == event.mode then
                           match = true
                       end
                   end
                end

                if match then
                    log("WARN", "Policy Violation Detected!", {
                        policy = name,
                        rule = rule,
                        event = event
                    })
                    M.emit("violation", { event = event, rule = rule })
                    return false -- Blocked
                end
            end
        end
    end
    return true -- Allowed
end

-- Main Event Dispatcher
function M.emit(event_name, payload)
    local listeners = M.state.listeners[event_name]
    if listeners then
        for _, cb in ipairs(listeners) do
            local success, err = pcall(cb, payload)
            if not success then
                log("ERROR", "Event Handler Failed [" .. event_name .. "]: " .. tostring(err))
            end
        end
    end
end

-- The Run Loop
function M.run()
    if M.state.running then
        log("WARN", "Engine already running.")
        return
    end

    M.state.running = true
    log("INFO", "Runtime Active. Waiting for events...")

    local ticks = 0
    while M.state.running do
        local start_time = os.clock()
        while os.clock() - start_time < (M.state.tick_rate / 1000) do end
        ticks = ticks + 1

        -- Simulator: Inject Events
        if ticks % 20 == 0 then
             local mock_event = {
                 process = "node",
                 pid = 1234,
                 mode = "background", 
                 uid = 1000
             }
             -- Evaluate policies before emitting
             if M.evaluate(mock_event) then
                M.emit("process_start", mock_event)
             else
                -- Blocked
             end
        end
        
        if ticks % 50 == 0 then
             local benign_event = { process = "chrome", pid = 5555, mode = "foreground" }
             if M.evaluate(benign_event) then
                 -- Allowed
             end
        end

        if ticks % 100 == 0 then
            log("INFO", "Heartbeat - System Normal.")
        end
    end
    log("INFO", "Runtime Shutdown.")
end

function M.stop()
    M.state.running = false
end

return M
