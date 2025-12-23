from pyvis.network import Network
import networkx as nx

def render_graph(G, output_file="graph.html"):
    net = Network(height="750px", width="100%", bgcolor="#222222", font_color="white", select_menu=True)
    
    degrees = dict(G.in_degree())
    
    for node in G.nodes():
        size = 10 + (degrees.get(node, 0) * 5)
        G.nodes[node]['size'] = size
        G.nodes[node]['title'] = f"{node}\nCalled by: {degrees.get(node, 0)} places"

    net.from_nx(G)
    net.show_buttons(filter_=['physics'])
    net.save_graph(output_file)