import networkx as nx
from typing import List, Set

class SkillOntology:
    def __init__(self):
        self.graph = nx.DiGraph()
        self._build_seed_graph()

    def _build_seed_graph(self):
        # A basic seed ontology for Software Engineering
        # Edges represent "implies" or "related to" with a weight (confidence 0 to 1)
        # e.g., FastAPI implies Python and REST.
        relationships = [
            ("fastapi", "python", 1.0),
            ("fastapi", "rest", 0.9),
            ("django", "python", 1.0),
            ("react", "javascript", 1.0),
            ("react", "frontend", 0.9),
            ("kubernetes", "docker", 0.8),
            ("kubernetes", "devops", 0.9),
            ("pytorch", "python", 1.0),
            ("pytorch", "deep learning", 0.9),
            ("pytorch", "machine learning", 0.8),
            ("pandas", "python", 1.0),
            ("pandas", "data analysis", 0.9),
            ("pinecone", "vector database", 1.0),
            ("pinecone", "rag", 0.8),
            ("rag", "llm", 0.8),
            ("rag", "retrieval", 0.9),
            ("backend", "software engineering", 1.0),
        ]
        
        for source, target, weight in relationships:
            self.graph.add_edge(source.lower(), target.lower(), weight=weight)

    def expand_skills(self, explicit_skills: List[str]) -> dict:
        """
        Given a list of explicit skills, returns a dictionary of expanded skills mapped to their inferred confidence.
        """
        expanded = {}
        for skill in explicit_skills:
            skill_lower = skill.lower()
            expanded[skill_lower] = 1.0  # Explicit skill has 1.0 confidence
            
            if skill_lower in self.graph:
                # Get immediate successors (1 hop)
                for successor in self.graph.successors(skill_lower):
                    weight = self.graph[skill_lower][successor]['weight']
                    # Keep the maximum weight if the skill is reached through multiple paths
                    if successor not in expanded or expanded[successor] < weight:
                        expanded[successor] = weight
        return expanded
