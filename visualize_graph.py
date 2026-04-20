from agents.main_agent import agent_executor
import os

def save_graph_image(output_path: str = "graph.png"):
    """
    Saves the LangGraph architecture as a PNG image.
    Requires: pip install pygraphviz (or) use the mermaid binary.
    If you don't have graphviz, this script will generate the Mermaid text 
    which you can paste into https://mermaid.live
    """
    try:
        # Generate the PNG data
        graph_png = agent_executor.get_graph().draw_mermaid_png()
        
        with open(output_path, "wb") as f:
            f.write(graph_png)
        
        print(f"✅ Graph successfully saved to: {os.path.abspath(output_path)}")
        print("You can now open this image to see your agent's workflow.")
        
    except Exception as e:
        print(f"❌ Could not generate PNG automatically: {e}")
        print("\n--- MERMAID GRAPH TEXT ---")
        print("You can copy-paste the text below into https://mermaid.live to see the graph:")
        print("\n" + agent_executor.get_graph().draw_mermaid())
        print("--------------------------\n")

if __name__ == "__main__":
    save_graph_image()
