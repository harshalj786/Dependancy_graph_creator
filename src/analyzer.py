import ast

def get_imports(file_path):
    imports = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({'name': alias.name, 'level': 0, 'alias': alias.asname})
            elif isinstance(node, ast.ImportFrom):
                module = node.module if node.module else ""
                for alias in node.names:
                    imports.append({'name': module, 'level': node.level, 'import_name': alias.name, 'alias': alias.asname})
    except:
        pass
    return imports

def get_functions_and_calls(file_path):
    definitions = []
    calls = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                definitions.append(node.name)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.append({'type': 'direct', 'name': node.func.id})
                elif isinstance(node.func, ast.Attribute):
                    if isinstance(node.func.value, ast.Name):
                        calls.append({'type': 'attribute', 'module': node.func.value.id, 'name': node.func.attr})
    except:
        pass
    return definitions, calls