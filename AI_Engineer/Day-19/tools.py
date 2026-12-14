from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


def web_search(query):

    response = tavily.search(
        query=query,
        max_results=5
    )

    return response

import ast
import operator

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

        elif isinstance(node, ast.BinOp):
            op = OPERATORS.get(type(node.op))

            if op is None:
                raise ValueError("Unsupported operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if abs(right) > 1000000 or abs(left) > 1000000:
                raise ValueError("Number too large")

            return op(left, right)

        elif isinstance(node, ast.UnaryOp):
            op = OPERATORS.get(type(node.op))

            if op is None:
                raise ValueError("Unsupported operator")

            return op(evaluate(node.operand))

        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")

    result = evaluate(tree.body)

    if abs(result) > 1e15:
        raise ValueError("Result too large")

    return result