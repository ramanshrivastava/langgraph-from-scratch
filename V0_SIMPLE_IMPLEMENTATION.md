# LangGraph V0 - Simple Implementation Guide

## Overview

This is a minimal implementation of LangGraph that captures the core concepts in the simplest possible way. This version can be built in ~300 lines of Python code and serves as a foundation for understanding the framework.

### Purpose
Build a working graph execution system that demonstrates the core LangGraph concepts without complexity.

## Core Concepts (Simplified)

### 1. State
- Simple dictionary that gets passed between nodes
- No complex reducers - just dictionary updates
- Basic validation only

### 2. Nodes  
- Python functions that take state and return state updates
- Synchronous execution only
- No parallel processing in v0

### 3. Edges
- Simple connections between nodes
- Basic conditional routing
- Linear flow with branching

### 4. Graph
- Collection of nodes and edges
- Simple compilation step
- Sequential execution

## Implementation Structure

```
langgraph_v0/
├── simple_langgraph.py   # All core code in one file (~300 lines)
├── example_usage.py      # Simple examples
└── test_simple.py        # Basic tests
```

## Code Implementation

### 1. Core Classes (simple_langgraph.py)

```python
from typing import Dict, Any, Callable, Optional, List, Union
from dataclasses import dataclass
from enum import Enum

# State is just a dictionary
State = Dict[str, Any]
StateUpdate = Dict[str, Any]

class END:
    """Sentinel value to indicate graph termination"""
    pass

@dataclass
class Node:
    """Simple node wrapper"""
    name: str
    func: Callable[[State], StateUpdate]
    
    def __call__(self, state: State) -> StateUpdate:
        return self.func(state)

@dataclass
class Edge:
    """Simple edge between nodes"""
    source: str
    target: Union[str, type[END]]
    condition: Optional[Callable[[State], bool]] = None

class SimpleGraph:
    """Minimal graph implementation"""
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.entry_point: Optional[str] = None
        
    def add_node(self, name: str, func: Callable[[State], StateUpdate]):
        """Add a node to the graph"""
        self.nodes[name] = Node(name, func)
        
    def add_edge(self, source: str, target: Union[str, type[END]]):
        """Add a simple edge"""
        self.edges.append(Edge(source, target))
        
    def add_conditional_edge(
        self, 
        source: str,
        condition: Callable[[State], str],
        route_map: Dict[str, Union[str, type[END]]]
    ):
        """Add conditional routing"""
        # Store as multiple edges with conditions
        for result, target in route_map.items():
            edge = Edge(
                source=source,
                target=target,
                condition=lambda s, r=result: condition(s) == r
            )
            self.edges.append(edge)
    
    def set_entry_point(self, node_name: str):
        """Set where execution starts"""
        self.entry_point = node_name
        
    def compile(self) -> 'CompiledGraph':
        """Compile the graph for execution"""
        # Basic validation
        if not self.entry_point:
            raise ValueError("No entry point set")
        if self.entry_point not in self.nodes:
            raise ValueError(f"Entry point {self.entry_point} not found")
            
        return CompiledGraph(self)

class CompiledGraph:
    """Compiled executable graph"""
    
    def __init__(self, graph: SimpleGraph):
        self.graph = graph
        
    def invoke(self, initial_state: State) -> State:
        """Execute the graph with given initial state"""
        state = initial_state.copy()
        current_node = self.graph.entry_point
        visited = set()
        
        while current_node and current_node != END:
            # Prevent infinite loops
            if current_node in visited:
                if not self._should_continue(state, current_node):
                    break
            visited.add(current_node)
            
            # Execute node
            node = self.graph.nodes[current_node]
            updates = node(state)
            
            # Update state
            state.update(updates)
            
            # Find next node
            current_node = self._get_next_node(current_node, state)
            
        return state
    
    def _get_next_node(self, current: str, state: State) -> Optional[Union[str, type[END]]]:
        """Determine next node based on edges"""
        for edge in self.graph.edges:
            if edge.source == current:
                if edge.condition is None or edge.condition(state):
                    return edge.target
        return None
    
    def _should_continue(self, state: State, node: str) -> bool:
        """Simple loop detection - can be overridden"""
        # Check if state has a loop counter
        loop_key = f"_loop_count_{node}"
        state[loop_key] = state.get(loop_key, 0) + 1
        return state[loop_key] < 10  # Max 10 iterations per node

# Builder pattern for easier graph construction
class GraphBuilder:
    """Fluent interface for building graphs"""
    
    def __init__(self):
        self.graph = SimpleGraph()
        
    def add_node(self, name: str, func: Callable) -> 'GraphBuilder':
        self.graph.add_node(name, func)
        return self
        
    def add_edge(self, source: str, target: Union[str, type[END]]) -> 'GraphBuilder':
        self.graph.add_edge(source, target)
        return self
        
    def add_conditional_edge(
        self, 
        source: str,
        condition: Callable,
        route_map: Dict
    ) -> 'GraphBuilder':
        self.graph.add_conditional_edge(source, condition, route_map)
        return self
        
    def set_entry_point(self, node: str) -> 'GraphBuilder':
        self.graph.set_entry_point(node)
        return self
        
    def build(self) -> CompiledGraph:
        return self.graph.compile()
```

## Usage Examples

### Example 1: Simple Sequential Flow

```python
from simple_langgraph import GraphBuilder, END

# Define node functions
def input_node(state):
    return {"input": "Hello, World!"}

def process_node(state):
    processed = state["input"].upper()
    return {"processed": processed}

def output_node(state):
    return {"output": f"Result: {state['processed']}"}

# Build graph
graph = (GraphBuilder()
    .add_node("input", input_node)
    .add_node("process", process_node)  
    .add_node("output", output_node)
    .add_edge("input", "process")
    .add_edge("process", "output")
    .add_edge("output", END)
    .set_entry_point("input")
    .build()
)

# Execute
result = graph.invoke({})
print(result)  # {'input': 'Hello, World!', 'processed': 'HELLO, WORLD!', 'output': 'Result: HELLO, WORLD!'}
```

### Example 2: Conditional Branching

```python
def check_input(state):
    value = state.get("value", 0)
    return {"value": value, "is_positive": value > 0}

def positive_path(state):
    return {"result": f"Positive: {state['value']}"}

def negative_path(state):
    return {"result": f"Negative or Zero: {state['value']}"}

def router(state):
    return "positive" if state.get("is_positive") else "negative"

# Build graph with conditional routing
graph = (GraphBuilder()
    .add_node("check", check_input)
    .add_node("positive", positive_path)
    .add_node("negative", negative_path)
    .add_conditional_edge("check", router, {
        "positive": "positive",
        "negative": "negative"
    })
    .add_edge("positive", END)
    .add_edge("negative", END)
    .set_entry_point("check")
    .build()
)

# Test with different inputs
print(graph.invoke({"value": 5}))   # Goes through positive path
print(graph.invoke({"value": -3}))  # Goes through negative path
```

### Example 3: Simple Loop

```python
def counter_node(state):
    count = state.get("count", 0) + 1
    return {"count": count}

def check_count(state):
    if state["count"] >= 5:
        return "done"
    return "continue"

def done_node(state):
    return {"message": f"Counted to {state['count']}"}

graph = (GraphBuilder()
    .add_node("counter", counter_node)
    .add_node("done", done_node)
    .add_conditional_edge("counter", check_count, {
        "continue": "counter",  # Loop back
        "done": "done"
    })
    .add_edge("done", END)
    .set_entry_point("counter")
    .build()
)

result = graph.invoke({})
print(result)  # {'count': 5, 'message': 'Counted to 5'}
```

## Testing Strategy

### Basic Test Cases (test_simple.py)

```python
import pytest
from simple_langgraph import GraphBuilder, END

def test_simple_linear_flow():
    """Test basic sequential execution"""
    def node1(state):
        return {"step1": "done"}
    
    def node2(state):
        return {"step2": "done"}
    
    graph = (GraphBuilder()
        .add_node("n1", node1)
        .add_node("n2", node2)
        .add_edge("n1", "n2")
        .add_edge("n2", END)
        .set_entry_point("n1")
        .build()
    )
    
    result = graph.invoke({})
    assert result == {"step1": "done", "step2": "done"}

def test_conditional_routing():
    """Test conditional edge routing"""
    def router(state):
        return "a" if state.get("go_to_a") else "b"
    
    def node_a(state):
        return {"visited": "a"}
    
    def node_b(state):
        return {"visited": "b"}
    
    graph = (GraphBuilder()
        .add_node("start", lambda s: s)
        .add_node("a", node_a)
        .add_node("b", node_b)
        .add_conditional_edge("start", router, {"a": "a", "b": "b"})
        .add_edge("a", END)
        .add_edge("b", END)
        .set_entry_point("start")
        .build()
    )
    
    assert graph.invoke({"go_to_a": True})["visited"] == "a"
    assert graph.invoke({"go_to_a": False})["visited"] == "b"

def test_state_accumulation():
    """Test that state accumulates across nodes"""
    graph = (GraphBuilder()
        .add_node("n1", lambda s: {"a": 1})
        .add_node("n2", lambda s: {"b": 2})
        .add_node("n3", lambda s: {"c": 3})
        .add_edge("n1", "n2")
        .add_edge("n2", "n3")
        .add_edge("n3", END)
        .set_entry_point("n1")
        .build()
    )
    
    result = graph.invoke({})
    assert result == {"a": 1, "b": 2, "c": 3}
```

## Limitations of V0

1. **No Parallel Execution**: All nodes run sequentially
2. **Simple State Management**: No reducers or complex merge strategies
3. **No Checkpointing**: No ability to save/resume execution
4. **No Streaming**: Must wait for full execution to complete
5. **Basic Error Handling**: No sophisticated error recovery
6. **No Subgraphs**: Cannot compose graphs within graphs
7. **No Async Support**: Synchronous execution only

## Migration Path to Full Version

### Step 1: Add State Reducers
- Implement append, merge, and custom reducers
- Add state annotations

### Step 2: Add Checkpointing
- Create checkpoint interface
- Add in-memory checkpointer
- Enable save/resume functionality

### Step 3: Add Parallel Execution
- Implement super-step concept
- Add async node support
- Enable concurrent node execution

### Step 4: Add Message Passing
- Implement channels
- Add Pregel-style message passing
- Enable more complex communication patterns

### Step 5: Add Advanced Features
- Subgraph composition
- Streaming support
- Tool integration
- Multiple persistence backends

## Getting Started

1. **Copy the code**: Start with `simple_langgraph.py`
2. **Run examples**: Try the usage examples
3. **Write tests**: Ensure your implementation works
4. **Extend gradually**: Add features as needed
5. **Refactor**: Split into modules as complexity grows

## Summary

This V0 implementation provides:
- **Working graph execution** in ~300 lines
- **Core concepts** clearly demonstrated
- **Extensible foundation** for adding features
- **Easy to understand** codebase
- **Immediate value** for simple workflows

Perfect for:
- Learning LangGraph concepts
- Prototyping workflows
- Simple automation tasks
- Teaching/demonstration purposes

Not suitable for:
- Production systems requiring reliability
- Complex multi-agent systems
- High-performance requirements
- Systems needing persistence/recovery