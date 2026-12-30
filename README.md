# PlainForth · Original compiler and interpreter

**Eshaan Kumar** · [Research portfolio](https://k23eshaan-art.github.io/quant-research/) · Python 3.9+ · Standard library · [Compiler and VM](plainforth.py) · [Tests](test_plainforth.py)

**[PlainForth 2.0](https://github.com/k23eshaan-art/PLAINFORTH-v2.0)** adds a circular stack, an instruction tracer, loops, graph algorithms and an experimental x86 target. This first release keeps the compiler and interpreter in one Python file so you can trace a definition from source to execution.

## One word, two spellings

```forth
define square
    copy top multiply
end definition

7 square print top
```

This prints **49**. The equivalent Forth definition is `: square dup * ;`. The input 7 becomes 7 7 after copying, then 49 after multiplication. Both spellings can appear in the same definition.

The [equivalence test](test_plainforth.py) compares the compiled dictionaries. A separate rollback test pushes 9, runs failing submissions and checks that the stack still contains 9 and the dictionary is unchanged.

## Run the example and tests

From the repository root on Windows, Linux or macOS, use `python`, `python3` or `py -3` as appropriate.

```sh
python plainforth.py examples/square.pf
python -m unittest -v
python plainforth.py
```

All six tests passed in a local Windows run with Python 3.13. The final command opens the interactive prompt. Define a word and enter `:see square` to inspect its instructions. Use `:cancel` to discard unfinished input and `:quit` to exit.

## Vocabulary

The stack top is on the right. Each phrase is an exact, case-insensitive spelling. Spaces delimit tokens. A backslash starts a comment through the end of the line.

| English | Forth | Effect |
|---|---|---|
| copy top / copy second | DUP / OVER | Copy the top or second item |
| swap top two / discard top | SWAP / DROP | Exchange the top two or remove the top |
| add / subtract / multiply / divide | + / - / * / / | Combine the second item with the top item, in that order |
| is equal to / is less than / is greater than | = / < / > | Compare two integers, returning −1 for true or 0 for false |
| print top / show stack | . / .S | Print and remove the top, or display the whole stack |
| define / end definition | : / ; | Give an instruction sequence a name |
| if / otherwise / end if | IF / ELSE / THEN | Consume a flag and choose a branch |

```forth
define absolute
    copy top 0 is less than if
        0 swap top two subtract
    end if
end definition

-12 absolute print top
```

## Implementation scope

This first version implements signed integer arithmetic, nested decisions, named words, inspection and a multiline interpreter. Division truncates toward zero. The compiler resolves words before execution and patches branches to instruction offsets. User words can call earlier definitions. Each successful prompt submission or source file commits its stack changes, definitions and printed output together. Underflow, unknown words and division by zero leave the prior session state intact.

PlainForth is an experimental Forth subset. Loops, memory words, native machine-code output and ANS Forth conformance are outside this version.

## Related work

[PlainForth 2.0](https://github.com/k23eshaan-art/PLAINFORTH-v2.0) · [Algorithms and event data](https://github.com/k23eshaan-art/General-Research) · [Quantitative research](https://github.com/k23eshaan-art/quant-research)
