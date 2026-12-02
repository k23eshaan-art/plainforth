"""PlainForth: a small English-friendly Forth bytecode interpreter."""
import operator
import re
import sys
from pathlib import Path


class ForthError(Exception):
    pass


class Incomplete(ForthError):
    pass


ALIASES = {
    "copy top": "dup", "swap top two": "swap", "discard top": "drop",
    "copy second": "over", "add": "+", "subtract": "-", "multiply": "*",
    "divide": "/", "is equal to": "=", "is less than": "<",
    "is greater than": ">", "print top": ".", "show stack": ".s",
    "define": ":", "end definition": ";", "otherwise": "else",
    "end if": "then",
}


def quotient(a, b):
    if not b:
        raise ForthError("division by zero")
    magnitude = abs(a) // abs(b)
    return -magnitude if (a < 0) != (b < 0) else magnitude


BINARY = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": quotient,
          "=": lambda a, b: -int(a == b), "<": lambda a, b: -int(a < b),
          ">": lambda a, b: -int(a > b)}
BUILTINS = set(BINARY) | {"dup", "drop", "over", "swap", ".", ".s"}
CONTROL = {":", ";", "if", "else", "then"}
PHRASES = sorted(((key.split(), value) for key, value in ALIASES.items()),
                 key=lambda item: -len(item[0]))


def tokens(source):
    words = []
    for line in source.splitlines():
        words.extend(line.partition("\\")[0].lower().split())
    i = 0
    while i < len(words):
        for phrase, value in PHRASES:
            if words[i:i + len(phrase)] == phrase:
                yield value
                i += len(phrase)
                break
        else:
            yield words[i]
            i += 1


def compile_source(source, known):
    """Stage definitions and top-level instructions before committing either."""
    stream = iter(tokens(source))
    definitions = dict(known)
    main = []
    code = main
    name = None
    branches = []
    for word in stream:
        if word == ":":
            if name or branches:
                raise ForthError("definitions must start at top level")
            name = next(stream, None)
            if name is None:
                raise Incomplete("expected a definition name")
            if (not re.fullmatch(r"[a-z][a-z0-9_-]*", name)
                    or name in BUILTINS | CONTROL | definitions.keys()
                    or any(name == phrase[0] for phrase, _ in PHRASES)):
                raise ForthError(f"invalid or reserved definition name: {name}")
            code = []
        elif word == ";":
            if name is None or branches:
                raise ForthError("unexpected end of definition or unclosed IF")
            definitions[name] = tuple(code)
            name, code = None, main
        elif word == "if":
            branches.append(("if", len(code)))
            code.append(("jz", None))
        elif word == "else":
            if not branches or branches[-1][0] != "if":
                raise ForthError("ELSE requires IF")
            _, index = branches.pop()
            code[index] = ("jz", len(code) + 1)
            branches.append(("else", len(code)))
            code.append(("jmp", None))
        elif word == "then":
            if not branches:
                raise ForthError("THEN requires IF")
            _, index = branches.pop()
            code[index] = (code[index][0], len(code))
        elif re.fullmatch(r"[+-]?[0-9]+", word):
            code.append(("push", int(word)))
        elif word in BUILTINS:
            code.append(("primitive", word))
        elif word in definitions:
            code.append(("call", word))
        else:
            raise ForthError(f"unknown word: {word}")
    if name or branches:
        raise Incomplete("unfinished definition or IF")
    return definitions, tuple(main)


class VM:
    def __init__(self):
        self.stack = []
        self.dictionary = {}

    def run(self, source):
        dictionary, code = compile_source(source, self.dictionary)
        stack = self.stack.copy()
        frames = [(code, 0)]
        output = []
        while frames:
            code, pc = frames.pop()
            while pc < len(code):
                op, arg = code[pc]
                pc += 1
                if op == "push":
                    stack.append(arg)
                elif op == "call":
                    frames.append((code, pc))
                    code, pc = dictionary[arg], 0
                elif op == "jmp":
                    pc = arg
                elif op == "jz":
                    if not stack:
                        raise ForthError("IF needs a flag")
                    if stack.pop() == 0:
                        pc = arg
                else:
                    primitive(arg, stack, output)
        self.stack, self.dictionary = stack, dictionary
        return output


def primitive(word, stack, output):
    needed = (2 if word in BINARY or word in {"over", "swap"}
              else 0 if word == ".s" else 1)
    if len(stack) < needed:
        raise ForthError(f"{word} needs {needed} stack item(s)")
    if word in BINARY:
        a, b = stack[-2:]
        stack[-2:] = [BINARY[word](a, b)]
    elif word == "dup":
        stack.append(stack[-1])
    elif word == "over":
        stack.append(stack[-2])
    elif word == "swap":
        stack[-2], stack[-1] = stack[-1], stack[-2]
    elif word == "drop":
        stack.pop()
    elif word == ".":
        output.append(str(stack.pop()))
    else:
        output.append("[" + " ".join(map(str, stack)) + "]")


def repl(vm):
    pending = ""
    while True:
        try:
            line = input("... " if pending else "pf> ")
        except EOFError:
            if pending:
                raise ForthError("unfinished input at end of session")
            return
        command = line.strip().lower()
        if command == ":quit":
            return
        if command == ":cancel":
            pending = ""
            continue
        if not pending and command.startswith(":see "):
            name = command[5:].strip()
            if name in vm.dictionary:
                for i, (op, arg) in enumerate(vm.dictionary[name]):
                    print(i, op, arg)
            else:
                print("unknown definition:", name)
            continue
        pending += line + "\n"
        try:
            for result in vm.run(pending):
                print(result)
        except Incomplete:
            continue
        except ForthError as exc:
            print("error:", exc)
        pending = ""


def main(args):
    vm = VM()
    if len(args) > 1:
        print("usage: python plainforth.py [program.pf]", file=sys.stderr)
        return 2
    try:
        if args:
            for result in vm.run(Path(args[0]).read_text(encoding="utf-8")):
                print(result)
        else:
            repl(vm)
    except (ForthError, OSError, ValueError) as exc:
        print("error:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
