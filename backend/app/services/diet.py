import json, logging
from app.clients.llm import client, MODEL
from app.prompts.diet import DIET_AGENT_SYSTEM_PROMPT
from app.tools.diet import DIET_TOOLS, execute_tool_call
from app.schemas.calorie import CalorieRequest

logger = logging.getLogger(__name__)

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

def run_diet_agent(
    user_input: str,
    max_steps: int = 12,
    max_tool_calls: int = 24,
    *,
    calorie_request: CalorieRequest | None = None
):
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

    total_tool_calls = 0
    failed_tool_calls: set[tuple[str, str]] = set()

    for step in range(max_steps):

        message = request_agent_step(messages)
        messages.append(message)

        # Final response
        if not message.tool_calls:
            if message.content:
                return message.content

            raise RuntimeError("Agent returned an empty response")

        # Prevent excessive tool calls
        if total_tool_calls + len(message.tool_calls) > max_tool_calls:
            raise RuntimeError("Agent reached maximum tool call limit")

        # Execute multiple requested tools
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments
            if (tool_name == "calculate_calories" and calorie_request is not None):
                arguments = calorie_request.model_dump_json()

            total_tool_calls += 1

            print(f"Step {step + 1}: Executing {tool_name}")

            try:
                normalized_args = json.dumps(
                    json.loads(arguments), sort_keys=True
                )
            except json.JSONDecodeError:
                normalized_args = arguments

            call_key = (tool_name, normalized_args)

            if call_key in failed_tool_calls:
                result = {"error": "Identical tool call already failed. Do not retry."}
            else:
                result = execute_tool_call(tool_name, arguments)

                if "error" in result:
                    failed_tool_calls.add(call_key)
                    logger.warning("%s failed: %s", tool_name, result["error"])

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": json.dumps(result)
            })

    raise RuntimeError("Agent reached maximum iteration limit")

if __name__ == "__main__":

    result = run_diet_agent(
        "Calculate daily maintenance calories for a "
        "30-year-old male, 170 cm tall, weighing 80 kg, "
        "with a moderately active lifestyle. "
        "Also provide the nutritional information of "
        "100g of apple and 100g of banana."
    )

    print("\nFinal Response:")
    print(result)
