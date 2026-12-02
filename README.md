# PlainForth

A small Forth compiler and interpreter that lets you mix plain English phrases with traditional Forth words. Both compile to the same stack based bytecode.

Written in Python for Windows, Linux and macOS. Python 3.9+ is required. No packages to install.

```forth
define square
    copy top multiply
end definition

7 square print top
```

This prints **49**. The equivalent Forth definition is `: square dup * ;`. The input 7 becomes 7 7 after copying, then 49 after multiplication. Both spellings can appear in the same definition.

## Run from cmd.exe

```bat
py -3 plainforth.py examples\square.pf
py -3 plainforth.py
```

On systems with a `python3` command, use `python3 plainforth.py examples/square.pf`. At the interactive prompt, define a word and enter `:see square` to inspect its instructions. Use `:cancel` to discard unfinished input and `:quit` to exit.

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

## Tests

```bat
py -3 -m unittest -v
```
