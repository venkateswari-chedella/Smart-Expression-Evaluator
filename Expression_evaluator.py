import math
import re

class ExpressionEvaluator:

    def __init__(self):
        self.variables = {
            "pi": math.pi,
            "e": math.e
        }

        self.functions = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log10,
            "ln": math.log,
            "abs": abs,
            "floor": math.floor,
            "ceil": math.ceil,
            "factorial": math.factorial
        }

        self.user_functions = {}
        self.history = []

    def tokenize(self, expression):
        pattern = r'\d+(?:\.\d+)?|[A-Za-z_]\w*|[+\-*/%^(),=]'
        return re.findall(pattern, expression)

    def precedence(self, operator):
        if operator in ("+", "-"):
            return 1
        if operator in ("*", "/", "%"):
            return 2
        if operator == "^":
            return 3
        return 0

    def apply_operator(self, values, operators):
        operator = operators.pop()

        if len(values) < 2:
            raise ValueError("Incomplete expression")

        b = values.pop()
        a = values.pop()

        if operator == "+":
            values.append(a + b)
        elif operator == "-":
            values.append(a - b)
        elif operator == "*":
            values.append(a * b)
        elif operator == "/":
            if b == 0:
                raise ValueError("Division by zero")
            values.append(a / b)
        elif operator == "%":
            if b == 0:
                raise ValueError("Division by zero")
            values.append(a % b)
        elif operator == "^":
            values.append(a ** b)
        else:
            raise ValueError("Unknown operator")

    def call_function(self, name, value):
        if name in self.functions:
            try:
                return self.functions[name](value)
            except ValueError:
                raise ValueError(f"Invalid argument for {name}()")

        if name in self.user_functions:
            parameter, formula = self.user_functions[name]
            old_value = self.variables.get(parameter)
            self.variables[parameter] = value

            try:
                result = self.evaluate(formula)
            finally:
                if old_value is None:
                    self.variables.pop(parameter, None)
                else:
                    self.variables[parameter] = old_value

            return result

        raise ValueError(f"Unknown function: {name}")

    def evaluate(self, expression):
        tokens = self.tokenize(expression)

        if not tokens:
            raise ValueError("Empty expression")

        values = []
        operators = []
        i = 0

        while i < len(tokens):
            token = tokens[i]

            if re.fullmatch(r'\d+(?:\.\d+)?', token):
                values.append(float(token))

            elif token in self.variables:
                values.append(self.variables[token])

            elif token in self.functions or token in self.user_functions:
                operators.append(token)

            elif token == "(":
                operators.append(token)

            elif token == ")":
                while operators and operators[-1] != "(":
                    if operators[-1] in self.functions or operators[-1] in self.user_functions:
                        break
                    self.apply_operator(values, operators)

                if not operators:
                    raise ValueError("Mismatched parentheses")

                operators.pop()

                if operators and (operators[-1] in self.functions or operators[-1] in self.user_functions):
                    function_name = operators.pop()

                    if not values:
                        raise ValueError("Missing function argument")

                    value = values.pop()
                    result = self.call_function(function_name, value)
                    values.append(result)

            elif token in "+-*/%^":
                if token == "-" and (i == 0 or tokens[i - 1] in "+-*/%^("):
                    values.append(0)

                while (
                    operators
                    and operators[-1] != "("
                    and operators[-1] not in self.functions
                    and operators[-1] not in self.user_functions
                    and self.precedence(operators[-1]) >= self.precedence(token)
                ):
                    self.apply_operator(values, operators)

                operators.append(token)

            else:
                raise ValueError(f"Unknown token: {token}")

            i += 1

        while operators:
            if operators[-1] == "(":
                raise ValueError("Mismatched parentheses")

            if operators[-1] in self.functions or operators[-1] in self.user_functions:
                raise ValueError("Function missing parentheses")

            self.apply_operator(values, operators)

        if len(values) != 1:
            raise ValueError("Invalid expression")

        return values[0]

    def assign_variable(self, expression):
        match = re.fullmatch(
            r'\s*([A-Za-z_]\w*)\s*=\s*(.+)',
            expression
        )

        if not match:
            return False

        name = match.group(1)
        formula = match.group(2)
        value = self.evaluate(formula)

        self.variables[name] = value
        print(f"{name} = {value}")

        return True

    def define_function(self, expression):
        match = re.fullmatch(
            r'\s*define\s+([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*\)\s*=\s*(.+)',
            expression,
            re.IGNORECASE
        )

        if not match:
            return False

        name = match.group(1)
        parameter = match.group(2)
        formula = match.group(3)

        self.user_functions[name] = (parameter, formula)

        print(f"Function '{name}({parameter})' created.")

        return True

    def percentage(self, expression):
        match = re.fullmatch(
            r'\s*(.+?)\s*%\s*of\s*(.+)',
            expression,
            re.IGNORECASE
        )

        if match:
            percent = self.evaluate(match.group(1))
            value = self.evaluate(match.group(2))
            return percent / 100 * value

        return None

    def show_history(self):
        if not self.history:
            print("No history.")
            return

        for number, item in enumerate(self.history, start=1):
            print(f"{number}. {item}")

    def show_variables(self):
        for name, value in self.variables.items():
            print(f"{name} = {value}")

    def show_functions(self):
        print("Built-in:", ", ".join(self.functions.keys()))

        if self.user_functions:
            print("User-defined:", ", ".join(self.user_functions.keys()))


calculator = ExpressionEvaluator()

print("Expression Evaluator")
print("Type 'history', 'variables', 'functions' or 'exit'")

while True:
    try:
        expression = input("\n>>> ").strip()

        if expression.lower() == "exit":
            print("Goodbye!")
            break

        if expression.lower() == "history":
            calculator.show_history()
            continue

        if expression.lower() == "variables":
            calculator.show_variables()
            continue

        if expression.lower() == "functions":
            calculator.show_functions()
            continue

        if calculator.define_function(expression):
            continue

        if calculator.assign_variable(expression):
            calculator.history.append(expression)
            continue

        percentage_result = calculator.percentage(expression)

        if percentage_result is not None:
            result = percentage_result
        else:
            result = calculator.evaluate(expression)

        if isinstance(result, float) and result.is_integer():
            result = int(result)

        print("Result:", result)
        calculator.history.append(f"{expression} = {result}")

    except KeyboardInterrupt:
        print("\nProgram ended.")
        break

    except Exception as error:
        print("Error:", error)