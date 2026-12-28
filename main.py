import os

# Only these bytes matter: the six brackets and LF, the sole line separator.
# Scanning bytes (not decoded text) keeps every other UTF-8 byte, control
# character, BOM and NUL inert, exactly as the brief requires.
KEEP = b"()[]{}\n"
DELETE = bytes(byte for byte in range(256) if byte not in KEEP)
CLOSER_FOR = {40: 41, 91: 93, 123: 125}  # ( -> ), [ -> ], { -> }


def verdicts(data):
    out = []
    stack = bytearray()  # expected closers, innermost last
    ok = True
    for byte in data.translate(None, DELETE):
        if byte == 10:  # LF ends the line, wherever it stands
            out.append(b"true\n" if ok and not stack else b"false\n")
            stack.clear()
            ok = True
        elif not ok:
            continue  # line already unbalanced; only its LF matters now
        elif byte in CLOSER_FOR:
            stack.append(CLOSER_FOR[byte])
        elif stack and stack[-1] == byte:
            stack.pop()
        else:
            ok = False
    if data and not data.endswith(b"\n"):
        # The brief guarantees a trailing LF; a final unterminated line is
        # still answered rather than silently dropped.
        out.append(b"true\n" if ok and not stack else b"false\n")
    return b"".join(out)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    if len(names) != 1:
        raise SystemExit(f"expected exactly one .in file in {input_dir}, got {names}")
    name = names[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(verdicts(data))


if __name__ == "__main__":
    main()
