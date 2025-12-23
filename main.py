import argparse
import os
from src.graph_builder import build_graph
from src.visualizer import render_graph
from src.cloner import clone_repo, delete_repo

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--output", default="dependency_graph.html")
    parser.add_argument("--show-external", action="store_true")
    parser.add_argument("--keep-repo", action="store_true")
    parser.add_argument("--mode", choices=["file", "function"], default="file")
    args = parser.parse_args()

    target_path = args.path
    is_remote = args.path.startswith("http") or args.path.startswith("git@")

    if is_remote:
        print(f"Cloning {args.path}...")
        target_path = clone_repo(args.path)
        if not target_path: return

    if not os.path.exists(target_path):
        print(f"Path not found: {target_path}")
        return

    print(f"Scanning {target_path} in {args.mode} mode...")
    
    graph = build_graph(target_path, show_external=args.show_external, mode=args.mode)
    
    print(f"Nodes: {graph.number_of_nodes()} | Edges: {graph.number_of_edges()}")
    render_graph(graph, args.output)
    print(f"Graph saved to {args.output}")

    if is_remote and not args.keep_repo:
        delete_repo(target_path)

if __name__ == "__main__":
    main()