from tokens import TokenType

def functions(funcs: dict):
    return {
            # Trigonometric
            "sin": TokenType.FLOAT,
            "cos": TokenType.FLOAT,
            "tan": TokenType.FLOAT,
            "asin": TokenType.FLOAT,
            "acos": TokenType.FLOAT,
            "atan": TokenType.FLOAT,
            "atan2": TokenType.FLOAT,

            # Hyperbolic
            "sinh": TokenType.FLOAT,
            "cosh": TokenType.FLOAT,
            "tanh": TokenType.FLOAT,
            "asinh": TokenType.FLOAT,
            "acosh": TokenType.FLOAT,
            "atanh": TokenType.FLOAT,

            # Exponential / logarithmic
            "exp": TokenType.FLOAT,
            "exp2": TokenType.FLOAT,
            "expm1": TokenType.FLOAT,
            "log": TokenType.FLOAT,
            "log10": TokenType.FLOAT,
            "log2": TokenType.FLOAT,
            "log1p": TokenType.FLOAT,

            # Powers & roots
            "pow": TokenType.FLOAT,
            "sqrt": TokenType.FLOAT,
            "cbrt": TokenType.FLOAT,
            "hypot": TokenType.FLOAT,

            # Absolute / min / max / diff
            "fabs": TokenType.FLOAT,
            "fmax": TokenType.FLOAT,
            "fmin": TokenType.FLOAT,
            "fdim": TokenType.FLOAT,

            # Rounding
            "ceil": TokenType.FLOAT,
            "floor": TokenType.FLOAT,
            "trunc": TokenType.FLOAT,
            "round": TokenType.FLOAT,
            "rint": TokenType.FLOAT,
            "nearbyint": TokenType.FLOAT,

            # Remainder
            "fmod": TokenType.FLOAT,
            "remainder": TokenType.FLOAT,

            # Floating-point decomposition
            "frexp": TokenType.FLOAT,
            "ldexp": TokenType.FLOAT,
            "modf": TokenType.FLOAT,
            "scalbn": TokenType.FLOAT,
            "scalbln": TokenType.FLOAT,
            "ilogb": TokenType.FLOAT,
            "logb": TokenType.FLOAT,

            # Sign / next representable
            "copysign": TokenType.FLOAT,
            "nextafter": TokenType.FLOAT,
            "nexttoward": TokenType.FLOAT,

            # Gamma / error (common extensions)
            "tgamma": TokenType.FLOAT,
            "lgamma": TokenType.FLOAT,
            "erf": TokenType.FLOAT,
            "erfc": TokenType.FLOAT,
        }