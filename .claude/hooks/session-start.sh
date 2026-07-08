#!/bin/bash
set -euo pipefail

# Set up the dev-browser CLI in Claude Code on the web sessions.
# Local sessions are left untouched.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

PW_DIR="${PLAYWRIGHT_BROWSERS_PATH:-/opt/pw-browsers}"

# 1. Install the dev-browser CLI (idempotent).
command -v dev-browser >/dev/null 2>&1 || npm install -g dev-browser

# 2. Bootstrap dev-browser's daemon dependencies (~/.dev-browser). The
#    browser download itself is expected to fail — cdn.playwright.dev is
#    not on the environment's network allowlist — so tolerate the error;
#    step 3 wires up the pre-installed Chromium instead.
dev-browser install >/dev/null 2>&1 || true

# 3. Link the pre-installed Chromium builds into the paths that
#    dev-browser's bundled Playwright expects. The pre-installed build
#    revision usually differs from the one Playwright wants, so ask its
#    registry for the expected executable paths and symlink the existing
#    binaries there.
if [ -d /root/.dev-browser/node_modules/playwright-core ] && [ -d "$PW_DIR" ]; then
  chrome_src=$(find "$PW_DIR"/chromium-*/ -maxdepth 2 -name chrome -type f 2>/dev/null | head -1 || true)
  shell_src=$(find "$PW_DIR"/chromium_headless_shell-*/ -maxdepth 2 \( -name headless_shell -o -name chrome-headless-shell \) -type f 2>/dev/null | head -1 || true)

  node -e "
    const { registry } = require('/root/.dev-browser/node_modules/playwright-core/lib/server');
    for (const name of ['chromium', 'chromium-headless-shell']) {
      try { console.log(name + '=' + registry.findExecutable(name).executablePath()); } catch {}
    }
  " 2>/dev/null | while IFS='=' read -r name exe; do
    [ -n "$name" ] && [ -n "$exe" ] || continue
    case "$name" in
      chromium) src="$chrome_src" ;;
      chromium-headless-shell) src="$shell_src" ;;
      *) continue ;;
    esac
    if [ -n "$src" ] && [ ! -e "$exe" ]; then
      mkdir -p "$(dirname "$exe")"
      ln -sfn "$src" "$exe"
      build_dir=$(dirname "$(dirname "$exe")")
      touch "$build_dir/INSTALLATION_COMPLETE" "$build_dir/DEPENDENCIES_VALIDATED"
    fi
  done
fi

# 4. Trust the environment's TLS-interception CAs in Chromium's NSS store
#    so HTTPS pages load without certificate errors. Chromium reads
#    ~/.pki/nssdb, not the system bundle in /etc/ssl.
if [ -f /root/.ccr/ca-bundle.crt ]; then
  if ! command -v certutil >/dev/null 2>&1; then
    apt-get install -y libnss3-tools >/dev/null 2>&1 \
      || { apt-get update >/dev/null 2>&1 && apt-get install -y libnss3-tools >/dev/null 2>&1; } \
      || true
  fi
  if command -v certutil >/dev/null 2>&1; then
    mkdir -p "$HOME/.pki/nssdb"
    if [ ! -f "$HOME/.pki/nssdb/cert9.db" ]; then
      certutil -d sql:"$HOME/.pki/nssdb" -N --empty-password </dev/null 2>/dev/null || true
    fi
    tmpdir=$(mktemp -d)
    awk -v d="$tmpdir" '/BEGIN CERTIFICATE/{n++} {print > (d "/cert-" n ".pem")}' /root/.ccr/ca-bundle.crt
    for pem in "$tmpdir"/cert-*.pem; do
      subject=$(openssl x509 -in "$pem" -noout -subject 2>/dev/null || true)
      case "$subject" in
        *Anthropic*)
          nick=$(printf '%s' "$subject" | sed 's/.*CN = //; s/,.*//')
          certutil -d sql:"$HOME/.pki/nssdb" -A -t "C,," -n "$nick" -i "$pem" </dev/null 2>/dev/null || true
          ;;
      esac
    done
    rm -rf "$tmpdir"
  fi
fi

echo "dev-browser setup complete"
