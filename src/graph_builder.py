import os
import networkx as nx
from src.analyzer import get_imports, get_functions_and_calls
from src.utils import get_python_files, is_system_module

def resolve_module_path(current_file_path, root_dir, name, level, module_map):
    if level == 0:
        if name in module_map: return name
        return name
    
    current_dir = os.path.dirname(current_file_path)
    for _ in range(level - 1):
        current_dir = os.path.dirname(current_dir)
        
    if name:
        target_path = os.path.join(current_dir, name.replace(".", os.sep))
    else:
        target_path = current_dir

    rel_target = os.path.relpath(target_path, root_dir).replace(os.sep, ".")
    
    if rel_target in module_map: return rel_target
    if rel_target + ".py" in module_map: return rel_target + ".py"
    
    return None

def build_graph(root_dir, show_external=False, mode="file"):
    G = nx.DiGraph()
    files = get_python_files(root_dir)
    
    if mode == "file":
        module_map = {}
        for file_path in files:
            rel_path = os.path.relpath(file_path, root_dir)
            module_name = rel_path.replace(os.sep, ".").replace(".py", "")
            module_map[module_name] = file_path
            G.add_node(module_name, title=file_path, group="Internal", color="#97C2FC")

        for file_path in files:
            src_node = os.path.relpath(file_path, root_dir).replace(os.sep, ".").replace(".py", "")
            imports = get_imports(file_path)
            for imp in imports:
                target = resolve_module_path(file_path, root_dir, imp['name'], imp['level'], module_map)
                if target:
                    if target in module_map:
                        G.add_edge(src_node, target, color="blue")
                    elif show_external and not is_system_module(target):
                        G.add_node(target, group="External", color="#FFD700")
                        G.add_edge(src_node, target, color="gray")
        return G

    elif mode == "function":
        file_node_map = {} 
        function_map = {}
        
        for file_path in files:
            rel_path = os.path.relpath(file_path, root_dir)
            module_name = rel_path.replace(os.sep, ".").replace(".py", "")
            file_node_map[module_name] = file_path
            
            definitions, _ = get_functions_and_calls(file_path)
            for func in definitions:
                full_name = f"{module_name}.{func}"
                function_map[full_name] = True
                G.add_node(full_name, title=file_path, group="Function", color="#FF7F50")

        for file_path in files:
            current_module = os.path.relpath(file_path, root_dir).replace(os.sep, ".").replace(".py", "")
            imports = get_imports(file_path)
            _, calls = get_functions_and_calls(file_path)
            
            local_scope = {}
            for imp in imports:
                target_mod = resolve_module_path(file_path, root_dir, imp['name'], imp['level'], file_node_map)
                
                if 'import_name' in imp and imp['import_name']: 
                    alias = imp['alias'] if imp['alias'] else imp['import_name']
                    if target_mod:
                        local_scope[alias] = f"{target_mod}.{imp['import_name']}"
                else:
                    alias = imp['alias'] if imp['alias'] else imp['name']
                    if target_mod:
                        local_scope[alias] = target_mod

            for call in calls:
                target_func = None
                
                if call['type'] == 'direct':
                    potential = f"{current_module}.{call['name']}"
                    if potential in function_map:
                        target_func = potential
                    elif call['name'] in local_scope:
                         target_func = local_scope[call['name']]

                elif call['type'] == 'attribute':
                    if call['module'] in local_scope:
                        real_mod = local_scope[call['module']]
                        potential = f"{real_mod}.{call['name']}"
                        if potential in function_map:
                            target_func = potential

                if target_func:
                    if current_module not in G:
                        G.add_node(current_module, color="#97C2FC", group="File")
                    G.add_edge(current_module, target_func, color="#888888")

        return G