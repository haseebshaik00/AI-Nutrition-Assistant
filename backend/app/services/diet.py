import json
from app.clients.llm import client, MODEL
from app.prompts.diet import DIET_AGENT_SYSTEM_PROMPT
from app.tools.diet import DIET_TOOLS, execute_tool_call

# run_diet_agent() → Agent orchestrator
# request_agent_step() → LLM communication
# execute_tool_call() → Tool execution/dispatcher

def request_agent_step(messages: list):
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=DIET_TOOLS,
        tool_choice="auto"
    )
    return response.choices[0].message

def run_diet_agent(user_input: str, max_steps: int = 12):
    messages = [
        {
            "role": "system",
            "content": DIET_AGENT_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_input
        }
    ]

    for step in range(max_steps):

        # Ask the LLM to decide the next action
        message = request_agent_step(messages)

        # Store assistant response in conversation history
        messages.append(message)

        # Exit when the LLM has finished requesting tools
        if not message.tool_calls:
            return message.content

        # Execute requested tools
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            print(f"Step {step + 1}: Executing {tool_name}")

            result = execute_tool_call(tool_name, arguments)

            # Return tool result to the LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": json.dumps(result)
            })

    # Prevent infinite agent execution
    raise RuntimeError("Agent reached maximum iteration limit")

if __name__ == "__main__":

    result = run_diet_agent(
        "Tell me the nutritional information of "
        "100g of apple and 100g of banana."
    )

    print("\nFinal Response:")
    print(result)
    