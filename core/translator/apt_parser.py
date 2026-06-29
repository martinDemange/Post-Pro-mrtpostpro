"""APT file parser used by the project tests and tools."""

from pathlib import Path

import lark


class AptParser:
    """Parse APT source files with a small Lark grammar."""

    def __init__(self, filename):
        """Initialize the AptParser with the given filename and read its content."""
        self.filePath = filename
        self.content = self.read_APT_file(filename)
        self.grammar()
    
    def grammar(self):
        """### Grammar rule for parsing APT files into a tree structure with Lark-parser library.
        grammar rule :
        - Each new line can be a **COMMENT**, a **COMMAND**, a continuation od a command or a line break.
        - **COMMENT** starts with `$$` and can be followed by any characters until the end of the line
        - **COMMAND** starts with a `name` (capital letters followed by optional digits),
            an optional `slash` and the rest of the line as `arguments`
        - If a command end with a `$` it is a continuation of the next line, otherwise it is a complete command
        - The parser ignores new lines, white spaces and comment"""
        self.parser = lark.Lark(
            r"""
            start: line*

            line: comment
                | command
                | NEWLINE

            comment: COMMENT NEWLINE?
            command: NAME SLASH? ARG?

            COMMENT: /\$\$[^\n]*/
            NAME: /\(?[A-Z][A-Z0-9]*(\,[A-Z][A-Z0-9]*)?/
            SLASH: "/"
            ARG: /\,?[^\n]+\)?[^\n]/

            %import common.NEWLINE
            %import common.WS_INLINE
            %ignore NEWLINE
            %ignore WS_INLINE
            %ignore SLASH
            """,
            start="start",
            parser="lalr",
            propagate_positions=True,
        )

    def read_APT_file(self, filename):
        """Read the content of an APT file parsed and return it as a string."""
        with open(filename, encoding="utf-8") as file_handle:
            raw_content = file_handle.read()
        return self.parsing(raw_content)

    def parsing(self, content):
        """Parse the raw content of an APT file, handling line continuations and returning the cleaned content.
         - Lines ending with `$` are considered continuations of the next line, and the `$` is removed.
         - The resulting logical lines are joined together with newlines and returned as a single string."""
        phys_lines = content.splitlines()
        logical_lines = []
        for ln in phys_lines:
            if logical_lines and logical_lines[-1].rstrip().endswith('$'):
                logical_lines[-1] = logical_lines[-1].rstrip()[:-1] + ' ' + ln.strip()
            else:
                logical_lines.append(ln)

        return "\n".join(logical_lines)

    def is_APT_file(self, filename):
        """Check if the filename ends with .aptsources."""
        return filename.lower().endswith(".aptsources")

    def parse(self, command_str):
        """Parse the given command string using the Lark parser and return the parse tree."""
        return self.parser.parse(command_str)


def self_test(filename):
    """### Run a small parse check for one APT file.\n
    - Show the path of the file parsed
    - Check if the file is recognized as an APT file
    - Show the length of the content read
    - Check if the parsing was successful
    - Show the number of top-level commands parsed
    - Print the parsed tree in a readable format"""
    parser = AptParser(filename)
    tree = parser.parse(parser.content)
    print(f"APT file: {filename}")
    print(f"Is APT file: {parser.is_APT_file(filename)}")
    print(f"Content length: {len(parser.content)}")
    print(f"Parse OK: {tree is not None}")
    print(f"Root children: {len(tree.children)}")
    print("Parsed tree:")
    print(tree.pretty())


if __name__ == "__main__":
    test_file = Path(__file__).resolve().parent.parent.parent / "tests" / "aptsources" / "USINAGE1.aptsource"
    self_test(str(test_file))