#!/usr/bin/env python3
import sys
import re

# Reglas ancladas al INICIO del fragmento restante (por eso los patrones llevan ^)
TOKEN_SPECS = [
    ("L_LLAVE",     r"^\{"),
    ("R_LLAVE",     r"^\}"),
    ("L_CORCHETE",  r"^\["),
    ("R_CORCHETE",  r"^\]"),
    ("COMA",        r"^,"),
    ("DOS_PUNTOS",  r"^:"),
    ("STRING",      r"^\"[^\"]*\""),  # simple: sin escapes, cierra en la misma línea
    ("NUMBER",      r"^[0-9]+(?:\.[0-9]+)?(?:[eE][+\-]?[0-9]+)?"),
    ("PR_TRUE",     r"^(?:true)",  re.IGNORECASE),
    ("PR_FALSE",    r"^(?:false)", re.IGNORECASE),
    ("PR_NULL",     r"^(?:null)",  re.IGNORECASE),
]

COMPILED = []
for spec in TOKEN_SPECS:
    if len(spec) == 2:
        name, pat = spec
        flags = 0
    else:
        name, pat, flags = spec
    COMPILED.append((name, re.compile(pat, flags)))

LEAD_RE = re.compile(r"^[ \t]*")  # indentación inicial (espacios/tabs)

def tokenize_line(line: str) -> str:
    # 1) conservar la indentación del principio de la línea
    mlead = LEAD_RE.match(line)
    lead = mlead.group(0) if mlead else ""
    rest = line[len(lead):]

    tokens = []
    pos = 0

    while True:
        fragment = rest[pos:]
        if not fragment:
            break

        # 2) consumir espacios internos *en el fragmento*, SIN usar ^ ni pos en el match
        m_ws = re.match(r"[ \t\r\n]+", fragment)
        if m_ws:
            pos += m_ws.end()
            fragment = rest[pos:]
            if not fragment:
                break

        # 3) intentar cada token anclado al inicio del *fragmento*
        matched = False
        for name, rx in COMPILED:
            m_tok = rx.match(fragment)
            if m_tok:
                tokens.append(name)
                pos += m_tok.end()
                matched = True
                break

        if not matched:
            return f"{lead}ERROR_LEXICO"

    # 4) producir salida con la misma indentación y un solo espacio entre tokens
    return f"{lead}{' '.join(tokens)}"

def run(fin, fout):
    for raw in fin:
        line = raw.rstrip("\n")
        fout.write(tokenize_line(line) + "\n")

def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
        with open(in_path, "r", encoding="utf-8") as fin, \
             open(out_path, "w", encoding="utf-8") as fout:
            run(fin, fout)
    else:
        run(sys.stdin, sys.stdout)

if __name__ == "__main__":
    main()
