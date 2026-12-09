#!/usr/bin/env bash
# Publica una versión de las imágenes (R-13). Uso: scripts/release.sh X.Y.Z [--dry-run]
# Comprueba SemVer mayor que la última etiqueta, main limpia y al día, commits Conventional y
# [Unreleased] con entradas; actualiza VERSION y CHANGELOG.md, etiqueta vX.Y.Z y hace push. El
# workflow release.yml construye, analiza y publica ghcr.io/ivanamat/github-runner{,-autoscaler}:X.Y.Z.
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=${1:-}; DRY=${2:-}
fail() { echo "✗ $*" >&2; exit 1; }
[[ "$VERSION" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] || fail "Uso: scripts/release.sh X.Y.Z [--dry-run]"
[[ "$(git branch --show-current)" == main ]] || fail "Publica desde main."
[[ -z "$(git status --porcelain)" ]] || fail "Hay cambios sin confirmar."
git fetch --quiet --tags origin main
[[ "$(git rev-parse HEAD)" == "$(git rev-parse origin/main)" ]] || fail "main no está al día con origin."
git rev-parse -q --verify "refs/tags/v$VERSION" >/dev/null && fail "v$VERSION ya existe."
last=$(git tag --list 'v*' --sort=-v:refname | head -1)
if [[ -n "$last" ]]; then
  [[ "$(printf '%s\n%s\n' "${last#v}" "$VERSION" | sort -V | tail -1)" == "$VERSION" && "${last#v}" != "$VERSION" ]] || fail "$VERSION no es mayor que $last."
  npx --no -- commitlint --from "$last" --to HEAD
else
  git log --format=%H --reverse | while read -r h; do git log -1 --format=%B "$h" | npx --no -- commitlint; done
fi
awk '/^## \[Unreleased\]/{f=1;next} /^## \[/{f=0} f && /^- /{n++} END{exit n?0:1}' CHANGELOG.md || fail "[Unreleased] está vacío."
npx --no -- openspec validate --all --strict --no-interactive
[[ "$DRY" == --dry-run ]] && { echo "✓ Simulación correcta."; exit 0; }
echo "$VERSION" > VERSION
today=$(date +%F)
python3 - "$VERSION" "$today" <<'PY'
import sys, re
v, d = sys.argv[1], sys.argv[2]
t = open("CHANGELOG.md").read()
t = t.replace("## [Unreleased]", f"## [Unreleased]\n\n## [{v}] - {d}", 1)
open("CHANGELOG.md", "w").write(t)
PY
git add VERSION CHANGELOG.md
git commit -q -m "chore(release): v$VERSION"
git tag -a "v$VERSION" -m "github-runners $VERSION"
git push --quiet origin main "v$VERSION"
echo "✓ v$VERSION publicada. Sigue la release con: gh run watch"
