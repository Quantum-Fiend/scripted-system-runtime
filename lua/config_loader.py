import os

# Simple YAML Loader (Dependency Free)
# Parses a subset of YAML necessary for our config.
# Supports key: value, nested indentation (2 spaces), and basic types.

def load_yaml(path):
    config = {}
    if not os.path.exists(path):
        return config

    with open(path, 'r') as f:
        stack = [config]
        indents = [-1]
        
        for line in f:
            stripped = line.lstrip()
            if not stripped or stripped.startswith('#'):
                continue
            
            indent = len(line) - len(stripped)
            key, value = stripped.split(':', 1)
            key = key.strip()
            value = value.strip()
            
            # Parse Value
            if value.lower() == 'true': value = True
            elif value.lower() == 'false': value = False
            elif value.isdigit(): value = int(value)
            elif value.startswith('"') and value.endswith('"'): value = value[1:-1]
            
            # Handle Nesting
            while indent <= indents[-1]:
                indents.pop()
                stack.pop()
            
            current_scope = stack[-1]
            
            if not value and value != 0 and value != False:
                # This is a parent node
                new_dict = {}
                current_scope[key] = new_dict
                stack.append(new_dict)
                indents.append(indent)
            else:
                current_scope[key] = value
                
    return config
