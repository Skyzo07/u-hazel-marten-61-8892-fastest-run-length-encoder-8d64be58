import os


def encode(s):
    n = len(s)
    # A single run is the one case worth a direct count scan: it turns the
    # largest possible input into a constant-size answer.
    if n > 2 and s[0] == s[-1] == s[n // 2] and s.count(s[:1]) == n:
        return s[:1] + str(n).encode()

    # Byte-parallel (SWAR) run detection.  In little-endian order byte i of
    # the integer is s[i], so x ^ (x >> 8) is nonzero exactly at run ends
    # (the final byte included, since the shift brings in a zero).
    x = int.from_bytes(s, "little")
    diff = x ^ (x >> 8)
    lo = int.from_bytes(b"\x7f" * n, "little")
    hi = (lo | (lo << 1)) ^ lo
    # Classic nonzero-byte test, leaving one 0x01 byte per run end.
    end = ((((diff & lo) + lo) | diff) & hi) >> 7
    cont = (hi >> 7) ^ end

    if not cont:
        out = bytearray(2 * n)
        out[0::2] = s
        out[1::2] = b"1" * n
        return bytes(out)

    # Digit bytes at run ends, starting at '1'.  Each step keeps only the
    # ends whose run is at least one letter longer and bumps their digit.
    # The counter saturates at ';' (a run of 11 or more); ':' means 10.
    digits = end * 49
    top = 49
    long_mask = 0
    inc = end & (cont << 8)
    if inc:
        digits += inc
        top = 50
        for k in range(2, 11):
            inc &= cont << (8 * k)
            if not inc:
                break
            digits += inc
            top = 49 + k
            if k == 10:
                long_mask = inc

    # One interleaved buffer: masked run letters and digit bytes sit at run
    # ends, zeros everywhere else.  A single translate-delete compacts it
    # into the answer, which is far cheaper than compacting each column.
    out = bytearray(2 * n)
    out[0::2] = (x & (end * 255)).to_bytes(n, "little")
    out[1::2] = digits.to_bytes(n, "little")
    out = bytes(out).translate(None, b"\x00")

    if top <= 57:
        return out
    if b":" in out:
        out = out.replace(b":", b"10")
    if top <= 58:
        return out

    # Rare runs of 11+: recover each exact length from the distance to the
    # previous run end and splice its decimal form in place of ';'.
    parts = out.split(b";")
    mask_bytes = long_mask.to_bytes(n, "little")
    end_bytes = end.to_bytes(n, "little")
    result = [parts[0]]
    pos = -1
    for part in parts[1:]:
        pos = mask_bytes.find(b"\x01", pos + 1)
        prev = end_bytes.rfind(b"\x01", 0, pos)
        result.append(str(pos - prev if prev >= 0 else pos + 1).encode())
        result.append(part)
    return b"".join(result)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    if data[-1:] == b"\n":
        data = data[:-1]
    if data[-1:] == b"\r":
        data = data[:-1]
    answer = encode(data) if data else b""
    output_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, output_name), "wb") as handle:
        handle.write(answer)


main()
