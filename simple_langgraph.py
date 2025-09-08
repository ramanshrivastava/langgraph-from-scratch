"""
Simple LangGraph Implementation - V0
A minimal implementation of LangGraph's core concepts in ~300 lines
"""

from typing import Dict, Any, Callable, Optional, List, Union
from dataclasses import dataclass
from enum import Enum

# Type aliases for clarity
State = Dict[str, Any]
StateUpdate = Dict[str, Any]
NodeFunction = Callable[[State], StateUpdate]
ConditionFunction = Callable[[State], str]


class END:
    """Sentinel value to indicate graph termination"""
    pass


@dataclass
class Node:
    """Simple node wrapper for graph operations"""
    name: str
    func: NodeFunction
    
    def __call__(self, state: State) -> StateUpdate:
        """Execute the node function with the given state"""
        return self.func(state)


@dataclass
class Edge:
    """Simple edge between nodes"""
    source: str
    target: Union[str, type[END]]
    condition: Optional[Callable[[State], bool]] = None


class SimpleGraph:
    """Minimal graph implementation with nodes and edges"""
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.entry_point: Optional[str] = None
        
    def add_node(self, name: str, func: NodeFunction) -> None:
        """Add a node to the graph
        
        Args:
            name: Unique identifier for the node
            func: Function that processes state
        """
        if name in self.nodes:
            raise ValueError(f"Node '{name}' already exists")
        self.nodes[name] = Node(name, func)
        
    def add_edge(self, source: str, target: Union[str, type[END]]) -> None:
        """Add a simple edge between nodes
        
        Args:
            source: Source node name
            target: Target node name or END
        """
        if source not in self.nodes:
            raise ValueError(f"Source node '{source}' not found")
        if target != END and target not in self.nodes:
            raise ValueError(f"Target node '{target}' not found")
            
        self.edges.append(Edge(source, target))
        
    def add_conditional_edge(
        self, 
        source: str,
        condition: ConditionFunction,
        route_map: Dict[str, Union[str, type[END]]]
    ) -> None:
        """Add conditional routing from a node
        
        Args:
            source: Source node name
            condition: Function that returns a route key
            route_map: Mapping of condition results to target nodes
        """
        if source not in self.nodes:
            raise ValueError(f"Source node '{source}' not found")
            
        # Validate route map targets
        for route_key, target in route_map.items():
            if target != END and target not in self.nodes:
                raise ValueError(f"Target node '{target}' in route map not found")
        
        # Store as multiple edges with conditions
        for result, target in route_map.items():
            edge = Edge(
                source=source,
                target=target,
                condition=lambda s, r=result: condition(s) == r
            )
            self.edges.append(edge)
    
    def set_entry_point(self, node_name: str) -> None:
        """Set the starting node for execution
        
        Args:
            node_name: Name of the entry node
        """
        if node_name not in self.nodes:
            raise ValueError(f"Entry point node '{node_name}' not found")
        self.entry_point = node_name
        
    def compile(self) -> 'CompiledGraph':
        """Compile the graph for execution
        
        Returns:
            CompiledGraph ready for execution
            
        Raises:
            ValueError: If graph is invalid
        """
        # Basic validation
        if not self.entry_point:
            raise ValueError("No entry point set")
        if not self.nodes:
            raise ValueError("Graph has no nodes")
            
        # Check for orphaned nodes (nodes with no incoming edges except entry)
        nodes_with_incoming = {self.entry_point}
        for edge in self.edges:
            if edge.target != END:
                nodes_with_incoming.add(edge.target)
                
        orphaned = set(self.nodes.keys()) - nodes_with_incoming
        if orphaned:
            print(f"Warning: Orphaned nodes detected: {orphaned}")
            
        return CompiledGraph(self)


class CompiledGraph:
    """Compiled executable graph"""
    
    def __init__(self, graph: SimpleGraph):
        self.graph = graph
        self._execution_count = 0
        
    def invoke(self, initial_state: Optional[State] = None) -> State:
        """Execute the graph with given initial state
        
        Args:
            initial_state: Starting state (empty dict if None)
            
        Returns:
            Final state after execution
        """
        state = (initial_state or {}).copy()
        current_node = self.graph.entry_point
        visited_path = []
        loop_counts = {}
        
        while current_node and current_node != END:
            # Track execution path
            visited_path.append(current_node)
            
            # Simple loop detection
            loop_key = f"{current_node}"
            loop_counts[loop_key] = loop_counts.get(loop_key, 0) + 1
            if loop_counts[loop_key] > 100:  # Max iterations per node
                print(f"Warning: Breaking potential infinite loop at node '{current_node}'")
                break
            
            # Execute node
            node = self.graph.nodes[current_node]
            try:
                updates = node(state)
                if updates:
                    state.update(updates)
            except Exception as e:
                raise RuntimeError(f"Error executing node '{current_node}': {e}")
            
            # Find next node
            current_node = self._get_next_node(current_node, state)
            
        # Store execution metadata
        state['__execution_path__'] = visited_path
        self._execution_count += 1
        
        return state
    
    def _get_next_node(self, current: str, state: State) -> Optional[Union[str, type[END]]]:
        """Determine next node based on edges
        
        Args:
            current: Current node name
            state: Current state
            
        Returns:
            Next node name, END, or None
        """
        # Find all edges from current node
        candidates = [e for e in self.graph.edges if e.source == current]
        
        if not candidates:
            return None
            
        # Check conditional edges first
        for edge in candidates:
            if edge.condition:
                try:
                    if edge.condition(state):
                        return edge.target
                except Exception as e:
                    print(f"Warning: Condition failed for edge {edge.source}->{edge.target}: {e}")
                    
        # Fall back to unconditional edges
        for edge in candidates:
            if edge.condition is None:
                return edge.target
                
        return None


class GraphBuilder:
    """Fluent interface for building graphs"""
    
    def __init__(self):
        self.graph = SimpleGraph()
        
    def add_node(self, name: str, func: NodeFunction) -> 'GraphBuilder':
        """Add a node to the graph
        
        Args:
            name: Node identifier
            func: Node function
            
        Returns:
            Self for chaining
        """
        self.graph.add_node(name, func)
        return self
        
    def add_edge(self, source: str, target: Union[str, type[END]]) -> 'GraphBuilder':
        """Add an edge between nodes
        
        Args:
            source: Source node
            target: Target node or END
            
        Returns:
            Self for chaining
        """
        self.graph.add_edge(source, target)
        return self
        
    def add_conditional_edge(
        self, 
        source: str,
        condition: ConditionFunction,
        route_map: Dict[str, Union[str, type[END]]]
    ) -> 'GraphBuilder':
        """Add conditional routing
        
        Args:
            source: Source node
            condition: Routing function
            route_map: Route mapping
            
        Returns:
            Self for chaining
        """
        self.graph.add_conditional_edge(source, condition, route_map)
        return self
        
    def set_entry_point(self, node: str) -> 'GraphBuilder':
        """Set the entry point
        
        Args:
            node: Entry node name
            
        Returns:
            Self for chaining
        """
        self.graph.set_entry_point(node)
        return self
        
    def build(self) -> CompiledGraph:
        """Build and compile the graph
        
        Returns:
            Compiled executable graph
        """
        return self.graph.compile()