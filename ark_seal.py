#!/usr/bin/env python3
# ARKANSYS PTY LTD | Open-Source SHA-256 Chain-of-Custody Seal & Audit CLI (MIT License)
import os, sys, hashlib, argparse

BANNER = """\033[1;38;5;46m
    ⬠  ARKANSYS // SHA-256 CHAIN-OF-CUSTODY SEAL
   ▝▜▆▇█▆▅◉▬  DETERMINISTIC INTEGRITY ENGINE\033[0m
"""

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk: break
            h.update(chunk)
    return h.hexdigest()

def cmd_seal(target):
    print(BANNER)
    target = os.path.abspath(target)
    if os.path.isfile(target):
        digest = sha256_file(target)
        sig_path = target + ".sig"
        with open(sig_path, "w", encoding="utf-8") as out:
            out.write(f"{digest}  {os.path.basename(target)}\n")
        print(f"\033[38;5;46m⬠ SEALED\033[0m  {os.path.basename(target)}  ──▶  \033[1m{digest[:16]}…\033[0m")
        print(f"📄 MANIFEST -> {sig_path}")
        return 0
    if os.path.isdir(target):
        entries = list()
        for root, dirs, files in os.walk(target):
            dirs.sort()
            for fn in sorted(files):
                if fn.endswith(".sig") or ".git" in root.split(os.sep): continue
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, target)
                digest = sha256_file(full)
                entries.append(f"{digest}  {rel}")
                print(f"\033[38;5;46m⬠ SEALED\033[0m  {rel:<34}  [{digest[:12]}…]")
        sig_path = os.path.join(target, "SHA256SUMS.sig")
        with open(sig_path, "w", encoding="utf-8") as out:
            out.write("\n".join(entries) + ("\n" if entries else ""))
        print(f"\n\033[1;38;5;46m🔒 CUSTODY LOCKED ({len(entries)} files)\033[0m -> {sig_path}")
        return 0
    print(f"\033[38;5;196m✘ ERR: Target not found -> {target}\033[0m", file=sys.stderr)
    return 1

def cmd_verify(target):
    print(BANNER)
    target = os.path.abspath(target)
    if os.path.isfile(target) and not target.endswith(".sig"):
        sig_path, base_dir = target + ".sig", os.path.dirname(target)
    elif os.path.isfile(target) and target.endswith(".sig"):
        sig_path, base_dir = target, os.path.dirname(target)
    elif os.path.isdir(target):
        sig_path, base_dir = os.path.join(target, "SHA256SUMS.sig"), target
    else:
        print(f"\033[38;5;196m✘ ERR: Target not found -> {target}\033[0m", file=sys.stderr)
        return 1
    if not os.path.isfile(sig_path):
        print(f"\033[38;5;196m✘ FAIL: Missing signature manifest -> {sig_path}\033[0m", file=sys.stderr)
        return 2
    ok_cnt, fail_cnt = 0, 0
    with open(sig_path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or "  " not in line: continue
            expected, rel = line.split("  ", 1)
            fpath = os.path.join(base_dir, rel)
            if not os.path.isfile(fpath):
                print(f"\033[38;5;214m⚠ MISSING\033[0m  {rel}"); fail_cnt += 1; continue
            actual = sha256_file(fpath)
            if actual == expected:
                print(f"\033[38;5;46m✔ VERIFIED\033[0m {rel:<34}  [{actual[:12]}…]"); ok_cnt += 1
            else:
                print(f"\033[38;5;196m✘ TAMPER\033[0m   {rel} (expected {expected[:12]}.. got {actual[:12]}..)"); fail_cnt += 1
    badge = "\033[1;38;5;46m⬠ INTEGRITY INTACT" if fail_cnt == 0 and ok_cnt > 0 else "\033[1;38;5;196m✘ INTEGRITY BREACH"
    print(f"\n{badge}\033[0m -> VERIFIED: {ok_cnt} | FAILED: {fail_cnt}")
    return 0 if fail_cnt == 0 and ok_cnt > 0 else 2

def main():
    p = argparse.ArgumentParser(description="ARKANSYS SHA-256 Chain-of-Custody Seal & Audit CLI")
    sub = p.add_subparsers(dest="cmd", required=True)
    p_s = sub.add_parser("seal", help="Generate .sig or SHA256SUMS.sig custody manifest")
    p_s.add_argument("target", help="File or directory path to seal")
    p_v = sub.add_parser("verify", help="Verify file or directory against .sig custody manifest")
    p_v.add_argument("target", help="File, .sig manifest, or directory path to verify")
    args = p.parse_args()
    sys.exit(cmd_seal(args.target) if args.cmd == "seal" else cmd_verify(args.target))

if __name__ == "__main__":
    main()
