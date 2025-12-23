import os
import sys

STD_LIB = set(sys.stdlib_module_names) | set(sys.builtin_module_names)

def get_python_files(root_dir):
    py_files = []
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith(".py"):
                py_files.append(os.path.join(root, file))
    return py_files

def is_system_module(module_name):
    base_module = module_name.split('.')[0]
    return base_module in STD_LIB