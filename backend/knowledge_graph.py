"""
Astrological Knowledge Graph Builder
====================================
Builds a graph database of astrological concepts, rules, and relationships
for advanced pattern discovery and query capabilities.

Features:
- Entity extraction (planets, houses, signs, nakshatras, yogas)
- Relationship mapping (aspects, lordships, karakas)
- Rule-entity linking
- Graph-based querying
- Similarity clustering
"""

import json
import re
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, field, asdict
from pathlib import Path
from collections import defaultdict
import hashlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class GraphNode:
    """A node in the knowledge graph."""
    node_id: str
    node_type: str  # planet, house, sign, nakshatra, yoga, rule, concept
    name: str
    attributes: Dict = field(default_factory=dict)
    embedding: List[float] = field(default_factory=list)


@dataclass
class GraphEdge:
    """An edge/relationship in the knowledge graph."""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: str  # owns, aspects, exalts_in, debilitates_in, karaka_for, causes, timing
    weight: float = 1.0
    attributes: Dict = field(default_factory=dict)
    source_rules: List[str] = field(default_factory=list)


# Predefined astrological relationships
PLANET_OWNS = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
    "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"],
    "Saturn": ["Capricorn", "Aquarius"],
    "Rahu": [],
    "Ketu": []
}

PLANET_EXALTS = {
    "Sun": ("Aries", 10),
    "Moon": ("Taurus", 3),
    "Mars": ("Capricorn", 28),
    "Mercury": ("Virgo", 15),
    "Jupiter": ("Cancer", 5),
    "Venus": ("Pisces", 27),
    "Saturn": ("Libra", 20),
    "Rahu": ("Taurus", 20),
    "Ketu": ("Scorpio", 20)
}

PLANET_DEBILITATES = {
    "Sun": ("Libra", 10),
    "Moon": ("Scorpio", 3),
    "Mars": ("Cancer", 28),
    "Mercury": ("Pisces", 15),
    "Jupiter": ("Capricorn", 5),
    "Venus": ("Virgo", 27),
    "Saturn": ("Aries", 20),
    "Rahu": ("Scorpio", 20),
    "Ketu": ("Taurus", 20)
}

PLANET_KARAKAS = {
    "Sun": ["soul", "father", "government", "authority", "health", "ego"],
    "Moon": ["mind", "mother", "emotions", "public", "water", "travel"],
    "Mars": ["energy", "siblings", "property", "courage", "surgery", "accidents"],
    "Mercury": ["intellect", "communication", "business", "friends", "education"],
    "Jupiter": ["wisdom", "children", "wealth", "teachers", "religion", "expansion"],
    "Venus": ["spouse", "love", "arts", "luxury", "vehicles", "beauty"],
    "Saturn": ["karma", "longevity", "discipline", "servants", "death", "delays"],
    "Rahu": ["obsession", "foreign", "technology", "illusion", "sudden"],
    "Ketu": ["spirituality", "moksha", "past", "detachment", "occult"]
}

HOUSE_SIGNIFICATIONS = {
    1: ["self", "body", "personality", "health", "fame"],
    2: ["wealth", "family", "speech", "food", "early education"],
    3: ["siblings", "courage", "communication", "short travel", "writing"],
    4: ["mother", "home", "property", "education", "happiness", "vehicles"],
    5: ["children", "intelligence", "creativity", "romance", "speculation"],
    6: ["enemies", "disease", "service", "debts", "competition"],
    7: ["spouse", "partnership", "business", "foreign travel", "death"],
    8: ["longevity", "transformation", "occult", "inheritance", "chronic disease"],
    9: ["father", "fortune", "religion", "higher education", "long travel", "guru"],
    10: ["career", "status", "government", "authority", "public life"],
    11: ["gains", "income", "elder siblings", "friends", "desires"],
    12: ["losses", "expenses", "foreign", "moksha", "isolation", "hospitals"]
}

NAKSHATRA_LORDS = {
    "Ashwini": "Ketu", "Bharani": "Venus", "Krittika": "Sun",
    "Rohini": "Moon", "Mrigashira": "Mars", "Ardra": "Rahu",
    "Punarvasu": "Jupiter", "Pushya": "Saturn", "Ashlesha": "Mercury",
    "Magha": "Ketu", "Purva Phalguni": "Venus", "Uttara Phalguni": "Sun",
    "Hasta": "Moon", "Chitra": "Mars", "Swati": "Rahu",
    "Vishakha": "Jupiter", "Anuradha": "Saturn", "Jyeshtha": "Mercury",
    "Mula": "Ketu", "Purva Ashadha": "Venus", "Uttara Ashadha": "Sun",
    "Shravana": "Moon", "Dhanishtha": "Mars", "Shatabhisha": "Rahu",
    "Purva Bhadrapada": "Jupiter", "Uttara Bhadrapada": "Saturn", "Revati": "Mercury"
}

ASPECT_TYPES = {
    "conjunction": {"angle": 0, "strength": 1.0},
    "opposition": {"angle": 180, "strength": 1.0},
    "trine": {"angle": 120, "strength": 0.8},
    "square": {"angle": 90, "strength": 0.7},
    "sextile": {"angle": 60, "strength": 0.5}
}


class AstroKnowledgeGraph:
    """Knowledge graph for astrological concepts and rules."""

    def __init__(self, output_dir: str = None):
        self.output_dir = Path(output_dir) if output_dir else Path("knowledge_graph")
        self.output_dir.mkdir(exist_ok=True)

        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []

        # Indexes for fast lookup
        self.nodes_by_type: Dict[str, List[str]] = defaultdict(list)
        self.edges_by_source: Dict[str, List[GraphEdge]] = defaultdict(list)
        self.edges_by_target: Dict[str, List[GraphEdge]] = defaultdict(list)
        self.edges_by_type: Dict[str, List[GraphEdge]] = defaultdict(list)

        # Initialize with base astrological entities
        self._initialize_base_entities()

    def _initialize_base_entities(self):
        """Create nodes for all base astrological entities."""
        # Planets
        for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
            node_id = f"planet_{planet.lower()}"
            self.add_node(GraphNode(
                node_id=node_id,
                node_type="planet",
                name=planet,
                attributes={
                    "owns": PLANET_OWNS.get(planet, []),
                    "exalts_in": PLANET_EXALTS.get(planet, (None, 0))[0],
                    "debilitates_in": PLANET_DEBILITATES.get(planet, (None, 0))[0],
                    "karakas": PLANET_KARAKAS.get(planet, [])
                }
            ))

        # Signs
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        for i, sign in enumerate(signs):
            node_id = f"sign_{sign.lower()}"
            self.add_node(GraphNode(
                node_id=node_id,
                node_type="sign",
                name=sign,
                attributes={
                    "number": i + 1,
                    "element": ["Fire", "Earth", "Air", "Water"][i % 4],
                    "modality": ["Cardinal", "Fixed", "Mutable"][i % 3]
                }
            ))

        # Houses
        for house in range(1, 13):
            node_id = f"house_{house}"
            self.add_node(GraphNode(
                node_id=node_id,
                node_type="house",
                name=f"House {house}",
                attributes={
                    "significations": HOUSE_SIGNIFICATIONS.get(house, []),
                    "kendra": house in [1, 4, 7, 10],
                    "trikona": house in [1, 5, 9],
                    "dusthana": house in [6, 8, 12],
                    "upachaya": house in [3, 6, 10, 11]
                }
            ))

        # Nakshatras
        for nakshatra, lord in NAKSHATRA_LORDS.items():
            node_id = f"nakshatra_{nakshatra.lower().replace(' ', '_')}"
            self.add_node(GraphNode(
                node_id=node_id,
                node_type="nakshatra",
                name=nakshatra,
                attributes={"lord": lord}
            ))

        # Create ownership edges
        for planet, signs in PLANET_OWNS.items():
            for sign in signs:
                self.add_edge(GraphEdge(
                    edge_id=f"owns_{planet}_{sign}",
                    source_id=f"planet_{planet.lower()}",
                    target_id=f"sign_{sign.lower()}",
                    edge_type="owns",
                    weight=1.0
                ))

        # Create exaltation/debilitation edges
        for planet, (sign, degree) in PLANET_EXALTS.items():
            if sign:
                self.add_edge(GraphEdge(
                    edge_id=f"exalts_{planet}_{sign}",
                    source_id=f"planet_{planet.lower()}",
                    target_id=f"sign_{sign.lower()}",
                    edge_type="exalts_in",
                    weight=1.0,
                    attributes={"degree": degree}
                ))

        for planet, (sign, degree) in PLANET_DEBILITATES.items():
            if sign:
                self.add_edge(GraphEdge(
                    edge_id=f"debilitates_{planet}_{sign}",
                    source_id=f"planet_{planet.lower()}",
                    target_id=f"sign_{sign.lower()}",
                    edge_type="debilitates_in",
                    weight=1.0,
                    attributes={"degree": degree}
                ))

        # Create nakshatra lord edges
        for nakshatra, lord in NAKSHATRA_LORDS.items():
            self.add_edge(GraphEdge(
                edge_id=f"rules_{lord}_{nakshatra}",
                source_id=f"planet_{lord.lower()}",
                target_id=f"nakshatra_{nakshatra.lower().replace(' ', '_')}",
                edge_type="rules_nakshatra",
                weight=1.0
            ))

        logger.info(f"Initialized graph with {len(self.nodes)} nodes and {len(self.edges)} edges")

    def add_node(self, node: GraphNode):
        """Add a node to the graph."""
        self.nodes[node.node_id] = node
        self.nodes_by_type[node.node_type].append(node.node_id)

    def add_edge(self, edge: GraphEdge):
        """Add an edge to the graph."""
        self.edges.append(edge)
        self.edges_by_source[edge.source_id].append(edge)
        self.edges_by_target[edge.target_id].append(edge)
        self.edges_by_type[edge.edge_type].append(edge)

    def add_rule_node(self, rule_data: Dict) -> str:
        """Add a rule as a node and create edges to related entities."""
        rule_id = rule_data.get("rule_id", f"rule_{len(self.nodes)}")
        node_id = f"rule_{rule_id}"

        # Create rule node
        rule_node = GraphNode(
            node_id=node_id,
            node_type="rule",
            name=rule_data.get("condition", "")[:100],
            attributes={
                "condition": rule_data.get("condition", ""),
                "result": rule_data.get("result", ""),
                "timing": rule_data.get("timing", ""),
                "source": rule_data.get("source_document", ""),
                "confidence": rule_data.get("confidence", 0.5),
                "rule_type": rule_data.get("rule_type", "general")
            }
        )
        self.add_node(rule_node)

        # Link to planets
        for planet in rule_data.get("planets", []):
            planet_id = f"planet_{planet.lower()}"
            if planet_id in self.nodes:
                self.add_edge(GraphEdge(
                    edge_id=f"involves_{node_id}_{planet_id}",
                    source_id=node_id,
                    target_id=planet_id,
                    edge_type="involves_planet",
                    weight=rule_data.get("confidence", 0.5)
                ))

        # Link to houses
        for house in rule_data.get("houses", []):
            house_id = f"house_{house}"
            if house_id in self.nodes:
                self.add_edge(GraphEdge(
                    edge_id=f"involves_{node_id}_{house_id}",
                    source_id=node_id,
                    target_id=house_id,
                    edge_type="involves_house",
                    weight=rule_data.get("confidence", 0.5)
                ))

        # Link to signs
        for sign in rule_data.get("signs", []):
            sign_id = f"sign_{sign.lower()}"
            if sign_id in self.nodes:
                self.add_edge(GraphEdge(
                    edge_id=f"involves_{node_id}_{sign_id}",
                    source_id=node_id,
                    target_id=sign_id,
                    edge_type="involves_sign",
                    weight=rule_data.get("confidence", 0.5)
                ))

        return node_id

    def add_yoga_node(self, yoga_name: str, definition: str, planets: List[str],
                      houses: List[int], result: str, source: str) -> str:
        """Add a yoga as a specialized node."""
        node_id = f"yoga_{yoga_name.lower().replace(' ', '_')}"

        if node_id in self.nodes:
            # Update existing yoga with additional source
            self.nodes[node_id].attributes.setdefault("sources", []).append(source)
            return node_id

        yoga_node = GraphNode(
            node_id=node_id,
            node_type="yoga",
            name=yoga_name,
            attributes={
                "definition": definition,
                "result": result,
                "sources": [source]
            }
        )
        self.add_node(yoga_node)

        # Link to planets
        for planet in planets:
            planet_id = f"planet_{planet.lower()}"
            if planet_id in self.nodes:
                self.add_edge(GraphEdge(
                    edge_id=f"forms_{node_id}_{planet_id}",
                    source_id=planet_id,
                    target_id=node_id,
                    edge_type="forms_yoga",
                    weight=1.0
                ))

        # Link to houses
        for house in houses:
            house_id = f"house_{house}"
            if house_id in self.nodes:
                self.add_edge(GraphEdge(
                    edge_id=f"yoga_in_{node_id}_{house_id}",
                    source_id=node_id,
                    target_id=house_id,
                    edge_type="yoga_involves_house",
                    weight=1.0
                ))

        return node_id

    def find_related_rules(self, entity_id: str, max_depth: int = 2) -> List[str]:
        """Find rules related to an entity through graph traversal."""
        visited = set()
        related_rules = []

        def traverse(node_id: str, depth: int):
            if depth > max_depth or node_id in visited:
                return
            visited.add(node_id)

            node = self.nodes.get(node_id)
            if node and node.node_type == "rule":
                related_rules.append(node_id)

            # Traverse outgoing edges
            for edge in self.edges_by_source.get(node_id, []):
                traverse(edge.target_id, depth + 1)

            # Traverse incoming edges
            for edge in self.edges_by_target.get(node_id, []):
                traverse(edge.source_id, depth + 1)

        traverse(entity_id, 0)
        return related_rules

    def find_path(self, source_id: str, target_id: str, max_depth: int = 4) -> Optional[List[str]]:
        """Find shortest path between two nodes."""
        if source_id not in self.nodes or target_id not in self.nodes:
            return None

        from collections import deque

        visited = {source_id}
        queue = deque([(source_id, [source_id])])

        while queue:
            current, path = queue.popleft()

            if current == target_id:
                return path

            if len(path) >= max_depth:
                continue

            # Get neighbors
            neighbors = set()
            for edge in self.edges_by_source.get(current, []):
                neighbors.add(edge.target_id)
            for edge in self.edges_by_target.get(current, []):
                neighbors.add(edge.source_id)

            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return None

    def get_entity_context(self, entity_id: str) -> Dict:
        """Get full context for an entity including all relationships."""
        if entity_id not in self.nodes:
            return {}

        node = self.nodes[entity_id]

        # Get all edges
        outgoing = [asdict(e) for e in self.edges_by_source.get(entity_id, [])]
        incoming = [asdict(e) for e in self.edges_by_target.get(entity_id, [])]

        # Get related rules
        related_rules = self.find_related_rules(entity_id)

        return {
            "node": asdict(node),
            "outgoing_edges": outgoing,
            "incoming_edges": incoming,
            "related_rules": related_rules,
            "related_rule_count": len(related_rules)
        }

    def find_similar_entities(self, entity_id: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Find entities similar to the given one based on shared connections."""
        if entity_id not in self.nodes:
            return []

        node = self.nodes[entity_id]

        # Get entity's connections
        connections = set()
        for edge in self.edges_by_source.get(entity_id, []):
            connections.add(edge.target_id)
        for edge in self.edges_by_target.get(entity_id, []):
            connections.add(edge.source_id)

        # Find other entities of same type with similar connections
        similarities = []
        for other_id in self.nodes_by_type.get(node.node_type, []):
            if other_id == entity_id:
                continue

            other_connections = set()
            for edge in self.edges_by_source.get(other_id, []):
                other_connections.add(edge.target_id)
            for edge in self.edges_by_target.get(other_id, []):
                other_connections.add(edge.source_id)

            # Jaccard similarity
            if connections or other_connections:
                intersection = len(connections & other_connections)
                union = len(connections | other_connections)
                similarity = intersection / union if union > 0 else 0
                similarities.append((other_id, similarity))

        similarities.sort(key=lambda x: -x[1])
        return similarities[:top_k]

    def export_to_json(self) -> Dict:
        """Export graph to JSON format."""
        return {
            "nodes": [asdict(n) for n in self.nodes.values()],
            "edges": [asdict(e) for e in self.edges],
            "stats": {
                "total_nodes": len(self.nodes),
                "total_edges": len(self.edges),
                "nodes_by_type": {k: len(v) for k, v in self.nodes_by_type.items()},
                "edges_by_type": {k: len(v) for k, v in self.edges_by_type.items()}
            }
        }

    def save(self):
        """Save graph to file."""
        graph_file = self.output_dir / "knowledge_graph.json"
        with open(graph_file, "w", encoding="utf-8") as f:
            json.dump(self.export_to_json(), f, indent=2, ensure_ascii=False)

        logger.info(f"Saved graph with {len(self.nodes)} nodes and {len(self.edges)} edges")
        return str(graph_file)

    def load(self, graph_file: str):
        """Load graph from file."""
        with open(graph_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.nodes = {}
        self.edges = []
        self.nodes_by_type = defaultdict(list)
        self.edges_by_source = defaultdict(list)
        self.edges_by_target = defaultdict(list)
        self.edges_by_type = defaultdict(list)

        for node_data in data.get("nodes", []):
            node = GraphNode(**node_data)
            self.add_node(node)

        for edge_data in data.get("edges", []):
            edge = GraphEdge(**edge_data)
            self.add_edge(edge)

        logger.info(f"Loaded graph with {len(self.nodes)} nodes and {len(self.edges)} edges")


def build_knowledge_graph(rules_file: str, output_dir: str = None) -> str:
    """Build knowledge graph from extracted rules."""
    # Load rules
    with open(rules_file, "r", encoding="utf-8") as f:
        rules = json.load(f)

    logger.info(f"Building knowledge graph from {len(rules)} rules")

    graph = AstroKnowledgeGraph(output_dir)

    # Add rules to graph
    for rule in rules:
        graph.add_rule_node(rule)

    return graph.save()


if __name__ == "__main__":
    result = build_knowledge_graph(
        "D:\\vedicastro\\backend\\extracted_knowledge\\mined_rules.json",
        "D:\\vedicastro\\backend\\extracted_knowledge"
    )
    print(f"Knowledge graph saved to: {result}")
