import json, logging, math
from app.clients.llm import client, MODEL, FUNCTION_CALLING_OPTIONS
from app.prompts.diet import DIET_AGENT_SYSTEM_PROMPT
from app.tools.diet import DIET_TOOLS, execute_tool_call
from app.schemas.calorie import CalorieRequest
from app.services.portion_optimizer import NUTRIENTS

logger = logging.getLogger(__name__)


def nutrition_result_error(result: dict) -> dict | None:
    """Reject nutrition records the portion optimizer cannot safely use."""
    invalid = []
    for field in (*NUTRIENTS, "weight_grams"):
        value = result.get(field)
        if value is None:
            reason = "missing"
        elif isinstance(value, bool) or not isinstance(value, (int, float)):
            reason = "not numeric"
        elif not math.isfinite(value):
            reason = "not finite"
        elif value < 0 or (field == "weight_grams" and value == 0):
            reason = "must be positive" if field == "weight_grams" else "negative"
        else:
            continue
        invalid.append({"field": field, "reason": reason})

    if invalid:
        return {
            "error": "Nutrition data unavailable for this food; choose an alternative.",
            "details": invalid
        }
    return None

# run_diet_agent() → Agent orchestrator
# request_agent_step() → LLM communication
# execute_tool_call() → Tool execution/dispatcher

def request_agent_step(messages: list):
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=DIET_TOOLS,
        tool_choice="auto",
        **FUNCTION_CALLING_OPTIONS
    )
    return response.choices[0].message

def run_diet_agent(
    user_input: str,
    max_steps: int = 12,
    max_tool_calls: int = 24,
    *,
    calorie_request: CalorieRequest | None = None,
    return_tool_results: bool = False):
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
    calorie_result = None
    nutrition_results = []
    failed_tool_calls: set[tuple[str, str]] = set()

    for step in range(max_steps):

        message = request_agent_step(messages)
        messages.append(message)

        # Final response
        if not message.tool_calls:

            if not message.content:
                raise RuntimeError("Agent returned an empty response")

            if return_tool_results:

                if calorie_result is None:
                    raise RuntimeError(
                        "No successful calorie calculation"
                    )

                if not nutrition_results:
                    raise RuntimeError(
                        "No successful nutrition results"
                    )

                return {
                    "content": message.content,
                    "calorie_result": calorie_result,
                    "nutrition_results": nutrition_results
                }

            return message.content

        # Prevent excessive tool calls
        if total_tool_calls + len(message.tool_calls) > max_tool_calls:
            raise RuntimeError("Agent reached maximum tool call limit")

        # Execute multiple requested tools
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            # Preserve original demographic values
            if (
                tool_name == "calculate_calories"
                and calorie_request is not None
            ):
                arguments = calorie_request.model_dump_json()

            total_tool_calls += 1

            print(f"Step {step + 1}: Executing {tool_name}")

            # Normalize arguments for failed-call detection
            try:
                normalized_args = json.dumps(
                    json.loads(arguments), sort_keys=True
                )
            except json.JSONDecodeError:
                normalized_args = arguments

            call_key = (tool_name, normalized_args)

            # Enforce calorie calculation before nutrition retrieval
            if (
                calorie_request is not None
                and tool_name == "analyze_nutrition"
                and calorie_result is None
            ):
                result = {
                    "error": "Call calculate_calories successfully first."
                }

            # Prevent repeated failed tool calls
            elif call_key in failed_tool_calls:
                result = {
                    "error": "Identical tool call already failed. Do not retry."
                }

            else:
                result = execute_tool_call(tool_name, arguments)

                if tool_name == "analyze_nutrition" and "error" not in result:
                    result = nutrition_result_error(result) or result

                if "error" in result:
                    failed_tool_calls.add(call_key)

                    logger.warning(
                        "%s failed: %s",
                        tool_name,
                        result["error"]
                    )

            # Collect successful tool results
            if "error" not in result:

                if (
                    tool_name == "calculate_calories"
                    and "maintenance_calories" in result
                ):
                    calorie_result = result

                elif tool_name == "analyze_nutrition":
                    nutrition_results.append(result)

            # Append tool response to conversation memory
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": json.dumps(result)
            })

    raise RuntimeError("Agent reached maximum iteration limit")
