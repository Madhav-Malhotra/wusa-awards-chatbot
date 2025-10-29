import networkx as nx
import pickle
from pathlib import Path
import json

def build_knowledge_graph():
    """
    Build a knowledge graph from processed awards.
    Creates nodes for awards and eligibility criteria.
    """
    # Load processed awards
    awards_file = Path("data/processed_awards.json")
    if not awards_file.exists():
        print("No processed awards found. Run data processor first.")
        return None

    with open(awards_file, 'r') as f:
        awards = json.load(f)

    # Create directed graph
    G = nx.DiGraph()

    for i, award in enumerate(awards):
        award_id = f"award_{i}"

        # Add award node
        G.add_node(award_id,
                   type="award",
                   title=award.get("title", "Unknown"),
                   amount=award.get("amount"),
                   deadline=award.get("deadline"),
                   description=award.get("description"),
                   url=award.get("url"))

        # Add tag nodes and relationships
        for tag in award.get("tags", []):
            tag_id = f"tag_{tag.lower().replace(' ', '_')}"
            if not G.has_node(tag_id):
                G.add_node(tag_id, type="tag", name=tag)
            G.add_edge(award_id, tag_id, relationship="hasTag")

        # Add eligibility criteria nodes
        for j, criteria in enumerate(award.get("eligibility", [])):
            if criteria:
                criteria_id = f"{award_id}_criteria_{j}"
                G.add_node(criteria_id, type="criteria", description=criteria)
                G.add_edge(award_id, criteria_id, relationship="requires")

    # Save graph
    output_file = Path("data/knowledge_graph.pkl")
    with open(output_file, 'wb') as f:
        pickle.dump(G, f)

    print(f"Knowledge graph built with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
    print(f"Saved to {output_file}")

    return G

def load_knowledge_graph():
    """Load existing knowledge graph"""
    graph_file = Path("data/knowledge_graph.pkl")
    if graph_file.exists():
        with open(graph_file, 'rb') as f:
            return pickle.load(f)
    return None

def query_awards_by_tags(tags):
    """Query awards by tags from knowledge graph"""
    G = load_knowledge_graph()
    if not G:
        return []

    matching_awards = []
    for node, data in G.nodes(data=True):
        if data.get("type") == "award":
            # Check if award has any of the requested tags
            award_tags = [t for s, t, d in G.out_edges(node, data=True)
                         if G.nodes[t].get("type") == "tag"]

            for tag in tags:
                tag_id = f"tag_{tag.lower().replace(' ', '_')}"
                if tag_id in award_tags:
                    matching_awards.append({
                        "id": node,
                        **data
                    })
                    break

    return matching_awards

if __name__ == "__main__":
    build_knowledge_graph()
