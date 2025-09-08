"""
Test suite for Simple LangGraph implementation
"""

import pytest
from simple_langgraph import GraphBuilder, SimpleGraph, END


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
    
    result = graph.invoke()
    assert result.get("step1") == "done"
    assert result.get("step2") == "done"
    assert "__execution_path__" in result
    assert result["__execution_path__"] == ["n1", "n2"]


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
    
    # Test path to A
    result_a = graph.invoke({"go_to_a": True})
    assert result_a["visited"] == "a"
    
    # Test path to B
    result_b = graph.invoke({"go_to_a": False})
    assert result_b["visited"] == "b"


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
    
    result = graph.invoke()
    assert result.get("a") == 1
    assert result.get("b") == 2
    assert result.get("c") == 3


def test_loop_execution():
    """Test loop execution with termination"""
    def increment(state):
        return {"counter": state.get("counter", 0) + 1}
    
    def check_counter(state):
        return "done" if state.get("counter", 0) >= 3 else "continue"
    
    graph = (GraphBuilder()
        .add_node("increment", increment)
        .add_conditional_edge("increment", check_counter, {
            "continue": "increment",
            "done": END
        })
        .set_entry_point("increment")
        .build()
    )
    
    result = graph.invoke()
    assert result.get("counter") == 3


def test_initial_state():
    """Test that initial state is preserved and updated"""
    def add_field(state):
        return {"new_field": "added"}
    
    graph = (GraphBuilder()
        .add_node("add", add_field)
        .add_edge("add", END)
        .set_entry_point("add")
        .build()
    )
    
    initial = {"existing": "value", "number": 42}
    result = graph.invoke(initial)
    
    assert result.get("existing") == "value"
    assert result.get("number") == 42
    assert result.get("new_field") == "added"


def test_empty_graph_validation():
    """Test that empty graph raises error"""
    graph = SimpleGraph()
    
    with pytest.raises(ValueError, match="No entry point"):
        graph.compile()


def test_invalid_entry_point():
    """Test that invalid entry point raises error"""
    graph = SimpleGraph()
    graph.add_node("node1", lambda s: s)
    
    with pytest.raises(ValueError, match="Entry point .* not found"):
        graph.set_entry_point("nonexistent")


def test_invalid_edge_source():
    """Test that invalid edge source raises error"""
    graph = SimpleGraph()
    graph.add_node("node1", lambda s: s)
    
    with pytest.raises(ValueError, match="Source node .* not found"):
        graph.add_edge("nonexistent", "node1")


def test_invalid_edge_target():
    """Test that invalid edge target raises error"""
    graph = SimpleGraph()
    graph.add_node("node1", lambda s: s)
    
    with pytest.raises(ValueError, match="Target node .* not found"):
        graph.add_edge("node1", "nonexistent")


def test_duplicate_node():
    """Test that duplicate node raises error"""
    graph = SimpleGraph()
    graph.add_node("node1", lambda s: s)
    
    with pytest.raises(ValueError, match="Node .* already exists"):
        graph.add_node("node1", lambda s: s)


def test_complex_branching():
    """Test complex multi-way branching"""
    def router(state):
        value = state.get("value", 0)
        if value < 0:
            return "negative"
        elif value == 0:
            return "zero"
        else:
            return "positive"
    
    def negative_node(state):
        return {"result": "negative"}
    
    def zero_node(state):
        return {"result": "zero"}
    
    def positive_node(state):
        return {"result": "positive"}
    
    graph = (GraphBuilder()
        .add_node("router", lambda s: s)
        .add_node("negative", negative_node)
        .add_node("zero", zero_node)
        .add_node("positive", positive_node)
        .add_conditional_edge("router", router, {
            "negative": "negative",
            "zero": "zero",
            "positive": "positive"
        })
        .add_edge("negative", END)
        .add_edge("zero", END)
        .add_edge("positive", END)
        .set_entry_point("router")
        .build()
    )
    
    assert graph.invoke({"value": -5})["result"] == "negative"
    assert graph.invoke({"value": 0})["result"] == "zero"
    assert graph.invoke({"value": 10})["result"] == "positive"


def test_node_error_handling():
    """Test that node errors are properly reported"""
    def failing_node(state):
        raise ValueError("Node failed!")
    
    graph = (GraphBuilder()
        .add_node("fail", failing_node)
        .add_edge("fail", END)
        .set_entry_point("fail")
        .build()
    )
    
    with pytest.raises(RuntimeError, match="Error executing node"):
        graph.invoke()


def test_infinite_loop_protection():
    """Test that infinite loops are detected and broken"""
    def loop_forever(state):
        return {"count": state.get("count", 0) + 1}
    
    def always_continue(state):
        return "loop"
    
    graph = (GraphBuilder()
        .add_node("loop", loop_forever)
        .add_conditional_edge("loop", always_continue, {
            "loop": "loop"
        })
        .set_entry_point("loop")
        .build()
    )
    
    # Should break after max iterations
    result = graph.invoke()
    assert result.get("count") == 100  # Max iterations


def test_execution_path_tracking():
    """Test that execution path is properly tracked"""
    def node_a(state):
        return {"a": True}
    
    def node_b(state):
        return {"b": True}
    
    def node_c(state):
        return {"c": True}
    
    graph = (GraphBuilder()
        .add_node("a", node_a)
        .add_node("b", node_b)
        .add_node("c", node_c)
        .add_edge("a", "b")
        .add_edge("b", "c")
        .add_edge("c", END)
        .set_entry_point("a")
        .build()
    )
    
    result = graph.invoke()
    assert result["__execution_path__"] == ["a", "b", "c"]


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])