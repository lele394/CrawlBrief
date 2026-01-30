#!/usr/bin/env python3

import sys
import re
import argparse
import os

# --- ANSI Escape Codes ---
# Basic Styles
RESET = "\033[0m"
BOLD = "\033[1m"
ITALIC = "\033[3m"        # Might not be supported everywhere, using underline as fallback if needed
UNDERLINE = "\033[4m"
STRIKETHROUGH = "\033[9m" # Might not be supported everywhere
# Colors (Foreground)
F_BLUE = "\033[34m"
F_ORANGE = "\033[33m"
F_CYAN = "\033[36m"
F_YELLOW = "\033[93m" # Brighter Yellow
F_GREEN = "\033[92m"  # Brighter Green
F_MAGENTA = "\033[95m"# Brighter Magenta
F_WHITE = "\033[97m"  # Bright White
F_DIM = "\033[2m"      # Dim/Grayish often used for subtle text

# --- Creative Formatting Choices ---
H1_STYLE = BOLD + F_YELLOW
H2_STYLE = BOLD + F_GREEN
H3_STYLE = BOLD + F_CYAN
H4_STYLE = BOLD + F_MAGENTA
H5_STYLE = BOLD + F_WHITE
H6_STYLE = BOLD + F_DIM
BOLD_STYLE = BOLD + F_ORANGE
ITALIC_STYLE = ITALIC # Use \033[3m if available, otherwise maybe UNDERLINE?
STRIKETHROUGH_STYLE = STRIKETHROUGH
LINK_STYLE = F_BLUE + UNDERLINE
INLINE_CODE_STYLE = F_CYAN
BLOCKQUOTE_STYLE = ITALIC + F_DIM # Combine italic and dim/gray
HR_CHAR = "─"

def get_terminal_width(default=80):
    """Gets terminal width, falling back to a default."""
    try:
        return os.get_terminal_size().columns
    except OSError:
        return default

TERMINAL_WIDTH = get_terminal_width()

def apply_inline_styles(line):
    """Applies inline markdown styles using regex and ANSI codes."""
    # Order matters! Apply more specific/longer ones first.

    # 1. Escape backslashes first to handle escaped markdown chars temporarily
    line = line.replace('\\\\', '\x01').replace('\\`', '\x02').replace('\\*', '\x03') \
               .replace('\\_', '\x04').replace('\\~', '\x05').replace('\\|', '\x06') \
               .replace('\\>', '\x07').replace('\\#', '\x08').replace('\\!', '\x09') \
               .replace('\\[', '\x0A').replace('\\]', '\x0B').replace('\\(', '\x0C') \
               .replace('\\)', '\x0D')

    # 1.5. Detect bullet point lines and make the bullet bold
    bullet_match = re.match(r'^(\s*)[-*]\s+(.+)$', line)
    if bullet_match:
        indent = bullet_match.group(1)
        content = bullet_match.group(2)
        line = f"{indent}{BOLD_STYLE}-{RESET} {content}"

    # 2. Inline Code (Highest precedence after escapes)
    line = re.sub(r'`([^`]+?)`', rf'{INLINE_CODE_STYLE}\1{RESET}', line)

    # 3. Bold and Italic Combinations
    line = re.sub(r'\*\*\*([^*]+?)\*\*\*', rf'{BOLD_STYLE}{ITALIC_STYLE}\1{RESET}', line)
    line = re.sub(r'___([^_]+?)___', rf'{BOLD_STYLE}{ITALIC_STYLE}\1{RESET}', line)

    # 4. Bold
    line = re.sub(r'\*\*([^*]+?)\*\*', rf'{BOLD_STYLE}\1{RESET}', line)
    line = re.sub(r'__([^_]+?)__', rf'{BOLD_STYLE}\1{RESET}', line)

    # 5. Italic
    line = re.sub(r'\*([^*]+?)\*', rf'{ITALIC_STYLE}\1{RESET}', line)
    line = re.sub(r'_([^_]+?)_', rf'{ITALIC_STYLE}\1{RESET}', line)

    # 6. Strikethrough
    line = re.sub(r'~~([^~]+?)~~', rf'{STRIKETHROUGH_STYLE}\1{RESET}', line)

    # 7. Images (Display as link per requirement)
    line = re.sub(r'!\[([^\]]*)\]\(([^\)\s]+)(?:\s+"([^"]+)")?\)', rf'[Image: \1] ({LINK_STYLE}\2{RESET})', line)

    # 8. Links
    line = re.sub(r'\[([^\]]+)\]\(([^\)\s]+)(?:\s+"([^"]+)")?\)', rf'\1 ({LINK_STYLE}\2{RESET})', line)

    # 9. Restore escaped characters
    line = line.replace('\x01', '\\').replace('\x02', '`').replace('\x03', '*') \
               .replace('\x04', '_').replace('\x05', '~').replace('\x06', '|') \
               .replace('\x07', '>').replace('\x08', '#').replace('\x09', '!') \
               .replace('\x0A', '[').replace('\x0B', ']').replace('\x0C', '(') \
               .replace('\x0D', ')')

    return line

def render_markdown(text):
    """Render markdown text to ANSI-colored plain text."""
    lines = text.splitlines()
    output = []

    def emit(value=""):
        output.append(value)

    in_code_block = False
    code_lang = ""
    list_level_stack = [] # Track indentation levels for lists

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        original_line = line # Keep original for lookahead/checks

        # --- Fenced Code Blocks ---
        code_fence_match = re.match(r'^(```|~~~)(.*)', line)
        if code_fence_match:
            if not in_code_block:
                in_code_block = True
                code_lang = code_fence_match.group(2).strip()
                lang_display = f" ({code_lang})" if code_lang else ""
                emit(f"{F_DIM}--- Code Block{lang_display} ---{RESET}")
                i += 1
                continue # Move to next line
            else:
                in_code_block = False
                emit(f"{F_DIM}--- End Code Block ---{RESET}")
                i += 1
                continue # Move to next line

        if in_code_block:
            # Apply simple color to code lines
            emit(f"{F_CYAN}{line}{RESET}")
            i += 1
            continue

        # --- Headings (like # H1) ---
        heading_match = re.match(r'^(#+)\s+(.*?)#*\s*$', line)
        if heading_match:
            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            styled_text = apply_inline_styles(text)
            emit() # Add space before heading
            if level == 1:
                emit(f"{H1_STYLE}{styled_text}{RESET}")
            elif level == 2:
                emit(f"{H2_STYLE}{styled_text}{RESET}")
            elif level == 3:
                emit(f"{H3_STYLE}{styled_text}{RESET}")
            elif level == 4:
                emit(f"{H4_STYLE}{styled_text}{RESET}")
            elif level == 5:
                emit(f"{H5_STYLE}{styled_text}{RESET}")
            else:
                emit(f"{H6_STYLE}{styled_text}{RESET}")
            emit() # Add space after heading
            i += 1
            continue

        # --- Headings (like H1 === / H2 ---) ---
        if line.strip() and i + 1 < len(lines):
            next_line = lines[i+1].strip()
            if re.match(r'^===+\s*$', next_line):
                styled_text = apply_inline_styles(line)
                emit(f"\n{H1_STYLE}{styled_text}{RESET}\n")
                i += 2
                continue
            if re.match(r'^---+\s*$', next_line):
                styled_text = apply_inline_styles(line)
                emit(f"\n{H2_STYLE}{styled_text}{RESET}\n")
                i += 2
                continue

        # --- Horizontal Rules ---
        if re.match(r'^(?:---|\*\*\*|___)\s*$', line):
            emit(F_DIM + HR_CHAR * TERMINAL_WIDTH + RESET)
            i += 1
            continue

        # --- Blockquotes ---
        blockquote_match = re.match(r'^(\s*)((?:>\s*)+)(.*)', line)
        if blockquote_match:
            indent = blockquote_match.group(1)
            markers = blockquote_match.group(2) # Includes spaces after >
            content = blockquote_match.group(3)
            # Simple representation: keep the '>' markers and apply style
            styled_content = apply_inline_styles(content)
            emit(f"{indent}{BLOCKQUOTE_STYLE}{markers}{styled_content}{RESET}")
            i += 1
            continue

        # --- Lists ---
        list_match = re.match(r'^(\s*)([*+-]|\d+\.)\s+(.*)', line)
        if list_match:
            indent_space = list_match.group(1)
            marker = list_match.group(2)
            content = list_match.group(3)

            # Basic task list check (GFM)
            task_match = re.match(r'\[([ xX])\]\s+(.*)', content)
            if task_match:
                status = task_match.group(1).lower()
                task_content = task_match.group(2)
                marker_display = "[✔]" if status == 'x' else "[ ]"
                styled_content = apply_inline_styles(task_content)
                # Apply strikethrough if completed
                if status == 'x':
                    styled_content = f"{STRIKETHROUGH_STYLE}{styled_content}{RESET}"
                emit(f"{indent_space}{marker_display} {styled_content}")
            else:
                styled_content = apply_inline_styles(content)
                emit(f"{indent_space}{marker} {styled_content}")

            i += 1
            continue

        # --- Indented Code Blocks (Basic check) ---
        # Needs more context awareness to be perfect (e.g., not after list item)
        if line.startswith('    ') or line.startswith('\t'):
             # Check if the *previous* line was blank or also indented code
             prev_line_blank = (i == 0 or not lines[i-1].strip())
             prev_line_indented = (i > 0 and (lines[i-1].startswith('    ') or lines[i-1].startswith('\t')))

             # Simple heuristic: if prev line was blank or also indented, treat as code
             if prev_line_blank or prev_line_indented:
                 emit(f"{F_CYAN}{line}{RESET}") # Keep indentation
                 i += 1
                 continue
             # Otherwise, might be indented text within a list, handled by paragraph logic


        # --- Paragraphs (or lines not matching other blocks) ---
        if line.strip():
            # Check for simple table separator line (heuristic)
            if re.match(r'^\s*\|?.*[-|:]{3,}.*\|?\s*$', line) and i > 0 and '|' in lines[i-1]:
                 # Treat as part of a table - print dimly or just skip formatting
                 emit(F_DIM + line + RESET)
            # Check for simple table row (heuristic)
            elif '|' in line and i > 0 and '|' in lines[i-1]:
                 # Basic table row - apply inline styles within cells (simplistic)
                 parts = line.split('|')
                 processed_parts = []
                 for k, part in enumerate(parts):
                     if k == 0 or k == len(parts) - 1: # First/last part might be empty due to leading/trailing |
                         processed_parts.append(part) # Keep empty parts
                     else:
                         processed_parts.append(apply_inline_styles(part))
                 emit('|'.join(processed_parts))

            else:
                # Regular paragraph line
                emit(apply_inline_styles(line))
        else:
            # Blank line
            emit() # Preserve blank lines for spacing

        i += 1

    return "\n".join(output)


def parse_markdown(filepath):
    """Reads a markdown file and prints formatted output."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    formatted = render_markdown(content)
    print(formatted)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse a Markdown file and display a formatted version in the terminal.")
    parser.add_argument("filepath", help="Path to the Markdown file to parse.")
    args = parser.parse_args()

    parse_markdown(args.filepath)