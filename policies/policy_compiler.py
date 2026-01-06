import json
import sys
import re
import os

# Policy Compiler (Python Version)
# Compiles DSL policies into a JSON format for the Lua Runtime
# Uses a Python-based DSL (Class-based context managers)

class PolicyBuilder:
    def __init__(self):
        self.policies = []
        self.current_policy = None

    def policy(self, name):
        self.current_policy = {
            "name": name,
            "meta": {},
            "rules": [],
            "hooks": []
        }
        self.policies.append(self.current_policy)
        return self

    def meta(self, **kwargs):
        if self.current_policy:
            self.current_policy["meta"].update(kwargs)
        return self

    def forbid(self, **target):
        return RuleBuilder(self.current_policy, "forbid", target)

    def limit(self, **target):
        return RuleBuilder(self.current_policy, "limit", target)

    def deny(self, **target):
        return RuleBuilder(self.current_policy, "deny", target)

    def on_violation(self, handler_name):
        if self.current_policy:
            self.current_policy["hooks"].append({"event": "violation", "handler": handler_name})

    def export(self, path):
        with open(path, 'w') as f:
            json.dump(self.policies, f, indent=2)
        print(f"Successfully compiled {len(self.policies)} policies to {path}")

class RuleBuilder:
    def __init__(self, policy_dict, type_name, target):
        self.rule = {
            "type": type_name,
            "target": target,
            "conditions": [],
            "actions": []
        }
        policy_dict["rules"].append(self.rule)

    def condition(self, field, op, value):
        self.rule["conditions"].append({"field": field, "op": op, "value": value})
        return self

    def action(self, act):
        self.rule["actions"].append(act)
        return self

    def alert(self, severity, message):
        self.rule["actions"].append({"type": "alert", "severity": severity, "message": message})
        return self
        
    def match_name(self, pattern):
        # Store regex pattern as string prefix
        self.rule["conditions"].append({"field": "name", "op": "matches", "value": f"REGEX:{pattern}"})
        return self

    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

# --- DSL Loader ---
def load_dsl(file_path):
    builder = PolicyBuilder()
    
    # We will execute the python file in a context where 'policy' etc are available.
    # To keep it simple and safe-ish, we define wrapper functions that map to builder.
    
    def policy(name):
        builder.policy(name)
        return builder # logic simplified for flat structure

    # We need a bit more sophisticated context to mimic the Ruby nesting if we want exact syntax.
    # But since I am rewriting the source file anyway, I can just write standard Python code 
    # OR I can implement a parser. 
    # Let's support a Pythonic DSL structure.
    
    # For now, we will simply manually construct the policy in the input file 
    # by importing this compiler module if we want strict typing, 
    # OR we just exec with globals.
    
    # Let's assume the input file is valid Python code that allows us to build this.
    
    globs = {
        "policy": builder.policy,
        # We need to expose a way to access the current builder context
    }
    
    # Actually, simpler approach: The input file IS a python script that imports `compiler`.
    # But the user task implies converting the EXISTING Ruby file.
    # Since the Ruby file is simple, I will WRITE a converter that reads the Ruby file 
    # and parses it with Regex to JSON. This is more robust than expecting Python to run Ruby code.
    
    return builder

class RubyToJSONConverter:
    def __init__(self):
        self.policies = []
        self.current_policy = None
        self.current_rule = None

    def parse(self, content):
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'): continue

            # policy "name" do
            m_policy = re.match(r'policy\s+"([^"]+)"\s+do', line)
            if m_policy:
                self.current_policy = {
                    "name": m_policy.group(1),
                    "meta": {},
                    "rules": []
                }
                self.policies.append(self.current_policy)
                continue

            # forbid process: "node" do
            m_rule = re.match(r'(forbid|limit|deny)\s+([a-z]+):\s+(?::)?([a-z0-9_"]+)\s+do', line)
            if not m_rule:
                 # Try other format: limit resource: :cpu, to: "80%" do
                 m_rule = re.match(r'(forbid|limit|deny)\s+([a-z]+):\s+(?::)?([a-z0-9_"]+).*do', line)
            
            if m_rule and self.current_policy:
                self.current_rule = {
                    "type": m_rule.group(1),
                    "target": { m_rule.group(2): m_rule.group(3).replace('"', '') },
                    "conditions": [],
                    "actions": []
                }
                self.current_policy["rules"].append(self.current_rule)
                continue

            # condition :execution_mode, :eq, :background
            m_cond = re.match(r'condition\s+:([a-z_]+),\s+:([a-z_]+),\s+:?([a-z_]+)', line)
            if m_cond and self.current_rule:
                self.current_rule["conditions"].append({
                    "field": m_cond.group(1),
                    "op": m_cond.group(2),
                    "value": m_cond.group(3)
                })
                continue
            
            # action :kill
            m_action = re.match(r'action\s+:([a-z_]+)', line)
            if m_action and self.current_rule:
                self.current_rule["actions"].append(m_action.group(1))
                continue

            # end
            if line == "end":
                self.current_rule = None
                # If we were in a policy, this might close the policy or the rule.
                # Heuristic: indentation would be better but simple stack is ok.
                # Actually, for this regex parser, "end" is ambiguous.
                # We'll just ignore "end" as the structure is flat enough (rule inside policy).
                pass

    def export(self, path):
        with open(path, 'w') as f:
            json.dump(self.policies, f, indent=2)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python policy_compiler.py <input.rb> <output.json>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    try:
        with open(input_path, 'r') as f:
            content = f.read()
            
        converter = RubyToJSONConverter()
        converter.parse(content)
        converter.export(output_path)
        print(f"Converted {input_path} to {output_path}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
