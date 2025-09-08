"""
Example usage of the Simple LangGraph implementation
Demonstrates basic patterns and use cases
"""

from simple_langgraph import GraphBuilder, END


def example_1_sequential_flow():
    """Example 1: Simple Sequential Flow"""
    print("\n=== Example 1: Sequential Flow ===")
    
    # Define node functions
    def input_node(state):
        return {"input": "Hello, World!"}
    
    def process_node(state):
        processed = state.get("input", "").upper()
        return {"processed": processed}
    
    def output_node(state):
        return {"output": f"Result: {state.get('processed', '')}"}
    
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
    result = graph.invoke()
    print(f"Final state: {result}")
    print(f"Output: {result.get('output')}")
    return result


def example_2_conditional_branching():
    """Example 2: Conditional Branching"""
    print("\n=== Example 2: Conditional Branching ===")
    
    def check_input(state):
        value = state.get("value", 0)
        return {"value": value, "is_positive": value > 0}
    
    def positive_path(state):
        return {"result": f"Positive number: {state['value']}"}
    
    def negative_path(state):
        return {"result": f"Negative or zero: {state['value']}"}
    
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
    print("\nTesting with value=5:")
    result1 = graph.invoke({"value": 5})
    print(f"Result: {result1.get('result')}")
    
    print("\nTesting with value=-3:")
    result2 = graph.invoke({"value": -3})
    print(f"Result: {result2.get('result')}")
    
    print("\nTesting with value=0:")
    result3 = graph.invoke({"value": 0})
    print(f"Result: {result3.get('result')}")
    
    return result1, result2, result3


def example_3_loop():
    """Example 3: Simple Loop with Counter"""
    print("\n=== Example 3: Loop with Counter ===")
    
    def counter_node(state):
        count = state.get("count", 0) + 1
        print(f"  Counting: {count}")
        return {"count": count}
    
    def check_count(state):
        if state.get("count", 0) >= 5:
            return "done"
        return "continue"
    
    def done_node(state):
        return {"message": f"Finished! Counted to {state['count']}"}
    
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
    
    result = graph.invoke()
    print(f"Final message: {result.get('message')}")
    print(f"Execution path: {result.get('__execution_path__')}")
    return result


def example_4_data_pipeline():
    """Example 4: Data Processing Pipeline"""
    print("\n=== Example 4: Data Processing Pipeline ===")
    
    def fetch_data(state):
        # Simulate fetching data
        return {
            "raw_data": [1, 2, 3, 4, 5],
            "timestamp": "2024-01-01"
        }
    
    def validate_data(state):
        data = state.get("raw_data", [])
        is_valid = len(data) > 0
        return {
            "is_valid": is_valid,
            "validation_msg": "Data is valid" if is_valid else "No data found"
        }
    
    def transform_data(state):
        data = state.get("raw_data", [])
        transformed = [x * 2 for x in data]
        return {"transformed_data": transformed}
    
    def aggregate_data(state):
        data = state.get("transformed_data", [])
        return {
            "sum": sum(data),
            "count": len(data),
            "average": sum(data) / len(data) if data else 0
        }
    
    def error_handler(state):
        return {"error": "Data validation failed", "status": "error"}
    
    def success_handler(state):
        return {"status": "success", "summary": f"Processed {state.get('count', 0)} items"}
    
    def validation_router(state):
        return "transform" if state.get("is_valid") else "error"
    
    # Build the pipeline
    graph = (GraphBuilder()
        .add_node("fetch", fetch_data)
        .add_node("validate", validate_data)
        .add_node("transform", transform_data)
        .add_node("aggregate", aggregate_data)
        .add_node("error", error_handler)
        .add_node("success", success_handler)
        .add_edge("fetch", "validate")
        .add_conditional_edge("validate", validation_router, {
            "transform": "transform",
            "error": "error"
        })
        .add_edge("transform", "aggregate")
        .add_edge("aggregate", "success")
        .add_edge("error", END)
        .add_edge("success", END)
        .set_entry_point("fetch")
        .build()
    )
    
    result = graph.invoke()
    print(f"Status: {result.get('status')}")
    print(f"Summary: {result.get('summary')}")
    if result.get('status') == 'success':
        print(f"  Sum: {result.get('sum')}")
        print(f"  Average: {result.get('average')}")
    return result


def example_5_stateful_conversation():
    """Example 5: Stateful Conversation Flow"""
    print("\n=== Example 5: Stateful Conversation ===")
    
    def get_user_input(state):
        # Simulate user input
        messages = state.get("messages", [])
        if len(messages) == 0:
            user_msg = "Hello"
        elif len(messages) == 2:
            user_msg = "How are you?"
        elif len(messages) == 4:
            user_msg = "Goodbye"
        else:
            user_msg = "Tell me more"
        
        print(f"User: {user_msg}")
        messages.append({"role": "user", "content": user_msg})
        return {"messages": messages, "last_user_msg": user_msg}
    
    def generate_response(state):
        last_msg = state.get("last_user_msg", "")
        messages = state.get("messages", [])
        
        # Simple response logic
        if "hello" in last_msg.lower():
            response = "Hi there! How can I help you today?"
        elif "how are you" in last_msg.lower():
            response = "I'm doing great, thank you for asking!"
        elif "goodbye" in last_msg.lower():
            response = "Goodbye! Have a great day!"
        else:
            response = "That's interesting. Please tell me more."
        
        print(f"Bot: {response}")
        messages.append({"role": "assistant", "content": response})
        return {"messages": messages, "last_bot_msg": response}
    
    def should_continue(state):
        last_msg = state.get("last_user_msg", "")
        if "goodbye" in last_msg.lower():
            return "end"
        return "continue"
    
    def end_conversation(state):
        return {
            "conversation_ended": True,
            "total_messages": len(state.get("messages", []))
        }
    
    # Build conversation graph
    graph = (GraphBuilder()
        .add_node("user_input", get_user_input)
        .add_node("bot_response", generate_response)
        .add_node("end", end_conversation)
        .add_edge("user_input", "bot_response")
        .add_conditional_edge("bot_response", should_continue, {
            "continue": "user_input",  # Loop back for more conversation
            "end": "end"
        })
        .add_edge("end", END)
        .set_entry_point("user_input")
        .build()
    )
    
    result = graph.invoke({"messages": []})
    print(f"\nConversation ended with {result.get('total_messages')} messages")
    return result


def run_all_examples():
    """Run all examples"""
    print("=" * 50)
    print("Simple LangGraph Examples")
    print("=" * 50)
    
    # Run each example
    example_1_sequential_flow()
    example_2_conditional_branching()
    example_3_loop()
    example_4_data_pipeline()
    example_5_stateful_conversation()
    
    print("\n" + "=" * 50)
    print("All examples completed successfully!")
    print("=" * 50)


if __name__ == "__main__":
    run_all_examples()