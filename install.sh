#!/usr/bin/env bash
# agent-disk-burn installer — zero dependencies, Python 3.9+ stdlib only.
set -euo pipefail
REPO_RAW="https://raw.githubusercontent.com/scorpioboyznex/agent-disk-burn/main"
INSTALL_DIR="${AGENT_DISK_BURN_HOME:-$HOME/.local/share/agent-disk-burn}"
BIN_DIR="${AGENT_DISK_BURN_BIN:-$HOME/.local/bin}"
command -v python3 >/dev/null 2>&1 || { echo "agent-disk-burn needs python3 (3.9+)." >&2; exit 1; }
mkdir -p "$INSTALL_DIR" "$BIN_DIR"
curl -fsSL "$REPO_RAW/agent_disk_burn.py" -o "$INSTALL_DIR/agent_disk_burn.py"
chmod +x "$INSTALL_DIR/agent_disk_burn.py"
cat > "$BIN_DIR/agent-disk-burn" <<EOF
#!/usr/bin/env bash
exec python3 "$INSTALL_DIR/agent_disk_burn.py" "\$@"
EOF
chmod +x "$BIN_DIR/agent-disk-burn"
echo "✅ agent-disk-burn installed: $BIN_DIR/agent-disk-burn"
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) echo "⚠️  $BIN_DIR is not on your PATH. Add it, or run: $BIN_DIR/agent-disk-burn";; esac
echo "Try it:  agent-disk-burn --demo   (synthetic burning log)"
echo "Then:    agent-disk-burn          (audit your real agent logs, read-only)"
