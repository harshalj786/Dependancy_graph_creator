import streamlit as st
import networkx as nx
import os
import shutil
import tempfile
from pyvis.network import Network
from src.graph_builder import build_graph
from src.cloner import clone_repo

st.set_page_config(page_title="Code Dependency Visualizer", layout="wide")

def inject_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'JetBrains Mono', monospace;
        }
        
        h1 {
            color: #00FF99;
            text-shadow: 0 0 10px rgba(0,255,153,0.5);
            border-bottom: 2px solid #00FF99;
            padding-bottom: 10px;
        }

        .stDownloadButton button {
            background-color: #00FF99 !important;
            color: black !important;
            border-radius: 5px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .stDownloadButton button:hover {
            transform: scale(1.02);
            box-shadow: 0 0 15px #00FF99;
        }
        
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
        }

        .stTabs [data-baseweb="tab"] {
            height: 50px;
            white-space: pre-wrap;
            background-color: #1c1e21;
            border-radius: 5px;
            color: #FAFAFA;
            font-weight: bold;
        }

        .stTabs [aria-selected="true"] {
            background-color: #00FF99 !important;
            color: black !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """, unsafe_allow_html=True)

inject_custom_css()

st.title("🕸️ Code Dependency Visualizer")

with st.sidebar:
    st.header("⚡ System Control")
    repo_url = st.text_input("GitHub Repository URL", "https://github.com/psf/requests")
    mode = st.radio("Analysis Mode", ["Function Level (Detailed)", "File Level (Overview)"])
    show_external = st.checkbox("Show External Libraries", value=False)
    enable_physics = st.checkbox("Enable Browser Physics", value=False)
    
    analyze_btn = st.button("Initialize Scan")

@st.cache_resource(show_spinner="Engaging analysis engine...")
def process_repo(url, mode_selection, show_ext):
    temp_dir = clone_repo(url)
    if not temp_dir:
        return None, None
    
    internal_mode = "function" if "Function" in mode_selection else "file"
    G = build_graph(temp_dir, show_external=show_ext, mode=internal_mode)
    
    degrees = dict(G.in_degree())
    for node in G.nodes():
        size = 15 + (degrees.get(node, 0) * 5)
        G.nodes[node]['size'] = size
        G.nodes[node]['title'] = f"{node}\nCalled by: {degrees.get(node, 0)}"
        G.nodes[node]['label'] = node 

    return G, temp_dir

def generate_flat_file(root_dir):
    lines = []
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith((".py", ".md", ".txt", ".json", ".js", ".html", ".css", ".java", ".cpp")):
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, root_dir)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    lines.append(f"{'='*50}")
                    lines.append(f"FILE: {rel_path}")
                    lines.append(f"{'='*50}\n")
                    lines.append(content)
                    lines.append("\n\n")
                except:
                    lines.append(f"Error reading: {rel_path}\n")
    return "\n".join(lines)

if analyze_btn or "graph" in st.session_state:
    if analyze_btn:
        with st.spinner("Cloning repo and mapping nodes..."):
            G, temp_path = process_repo(repo_url, mode, show_external)
            
            if G:
                st.session_state["graph"] = G
                st.session_state["temp_path"] = temp_path
                st.success(f"System Online: {G.number_of_nodes()} Nodes | {G.number_of_edges()} Edges")
            else:
                st.error("Connection Failed: Could not clone repository.")

    if "graph" in st.session_state:
        G = st.session_state["graph"]
        temp_path = st.session_state["temp_path"]
        
        tab1, tab2 = st.tabs(["🕸️ Interactive Graph", "📁 Data Export"])
        
        with tab1:
            all_nodes = list(G.nodes())
            selected_nodes = st.multiselect("🔍 Search & Focus Protocol", all_nodes)

            if selected_nodes:
                subset = set(selected_nodes)
                for node in selected_nodes:
                    neighbors = list(G.neighbors(node)) + list(G.predecessors(node))
                    subset.update(neighbors)
                
                final_G = G.subgraph(subset)
                st.info(f"Focusing on {len(subset)} nodes")
            else:
                final_G = G

            if not enable_physics:
                with st.spinner("Calculating vector positions..."):
                    pos = nx.spring_layout(final_G, k=0.15, iterations=50, seed=42)

            with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp_file:
                path = tmp_file.name
            
            net = Network(height="700px", width="100%", bgcolor="#0E1117", font_color="#00FF99")
            net.from_nx(final_G)

            if not enable_physics:
                for node in net.nodes:
                    node_id = node['id']
                    if node_id in pos:
                        x, y = pos[node_id]
                        node['x'] = x * 1000  
                        node['y'] = y * 1000
                        node['physics'] = False 
                net.toggle_physics(False)
            else:
                net.show_buttons(filter_=['physics'])

            net.save_graph(path)
            
            with open(path, 'r', encoding='utf-8') as f:
                html_data = f.read()
            
            st.components.v1.html(html_data, height=750, scrolling=True)
            
            os.remove(path)

        with tab2:
            st.subheader("📥 Extract Source Code")
            st.markdown("Generate a flattened text file of the entire codebase for AI context.")
            
            flat_text = generate_flat_file(temp_path)
            
            st.download_button(
                label="🚀 DOWNLOAD FULL CODEBASE (.TXT)",
                data=flat_text,
                file_name="full_codebase.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            with st.expander("📄 View File Preview"):
                st.code(flat_text[:3000] + "\n... (truncated)", language="text")