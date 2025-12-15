-- runtime.lua: Main entry point for the Scripted System Runtime

package.path = package.path .. ";./lua/?.lua;./lua/engine/?.lua"

local core = require("core")
local events = require("definitions")

print("Initializing Scripted System Runtime...")

-- Initialize the engine
core.init()

-- Load policies (simulation)
core.load_policies("policies/ruby/example_policy.rb")

-- Start the main event loop
print("Starting Event Loop (Press Ctrl+C to stop)...")
core.run()
