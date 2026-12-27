# x

A lightweight, zero-dependency Python CLI tool that packs a repository's directory tree and source files into clean Markdown or XML context for LLMs.

## Usage

```bash
# Print Markdown context to stdout
python main.py .

# Save XML context to a file
python main.py . -f xml -o context.xml
