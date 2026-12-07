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

## Try the signed-division demo

Run the traditional Forth example and its PlainForth English equivalent:

```text
python plainforth.py examples/signed_division.fs
python plainforth.py examples/signed_division.pf
```

Both print the same five lines, beginning with `49` from squaring `7`. The remaining lines are the integer quotients `2`, `-2`, `-2`, and `2`.

If you have Gforth 0.7 or later, run the same traditional example and then the Gforth example with explicit division operators:

```text
gforth examples/signed_division.fs -e bye
gforth examples/gforth_explicit_division.fs -e bye
```

Gforth's default `/` uses floored division, which rounds toward negative infinity. PlainForth truncates toward zero. For example, `-7 3 /` yields `-3` in Gforth and `-2` in PlainForth. The explicit Gforth example uses `SM/REM` for symmetric division and `FM/MOD` for floored division. See the [Gforth integer division manual](https://gforth.org/manual/1.0/Integer-division.html) for details.

## Tests

```text
python -m unittest -v
python check_examples.py
```

To compare the same examples with Gforth, run `python check_examples.py --gforth`. On Windows, substitute `py -3` if that is how you launch Python.

To cite a specific release, use the metadata in [CITATION.cff](CITATION.cff) and include the version you used.
