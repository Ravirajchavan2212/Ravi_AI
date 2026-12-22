
import ast
import operator


# Only these mathematical operations are allowed.
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def calculate(expression):
    """Safely evaluate a basic mathematical expression."""

    try:
        tree = ast.parse(expression, mode="eval")

        def evaluate(node):

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant):
                if type(node.value) in (int, float):
                    return node.value

                raise ValueError("Only numbers are allowed.")

            if isinstance(node, ast.BinOp):
                operator_type = type(node.op)

                if operator_type not in ALLOWED_OPERATORS:
                    raise ValueError("Operation not allowed.")

                left = evaluate(node.left)
                right = evaluate(node.right)

                if operator_type is ast.Pow and abs(right) > 100:
                    raise ValueError("Exponent is too large.")

                return ALLOWED_OPERATORS[operator_type](
                    left, right
                )

            if isinstance(node, ast.UnaryOp):
                operator_type = type(node.op)

                if operator_type not in ALLOWED_OPERATORS:
                    raise ValueError("Operation not allowed.")

                return ALLOWED_OPERATORS[operator_type](
                    evaluate(node.operand)
                )

            raise ValueError("Invalid mathematical expression.")

        result = evaluate(tree)

        return {
            "success": True,
            "result": result
        }

    except ZeroDivisionError:
        return {
            "success": False,
            "error": "Cannot divide by zero."
        }

    except (SyntaxError, ValueError, TypeError, OverflowError):
        return {
            "success": False,
            "error": "Invalid or unsupported mathematical expression."
        }


# Registered tools
AVAILABLE_TOOLS = {
    "calculator": calculate
}


def execute_tool(tool_name, arguments):

    if tool_name not in AVAILABLE_TOOLS:
        return {
            "success": False,
            "error": "This tool is not available."
        }

    tool = AVAILABLE_TOOLS[tool_name]

    return tool(arguments)


if __name__ == "__main__":

    expression = input("Enter a mathematical expression: ")

    result = execute_tool("calculator", expression)

    if result["success"]:
        print("Result:", result["result"])
    else:
        print("Error:", result["error"])
