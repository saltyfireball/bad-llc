#!/usr/bin/env bash
# Build and publish the site and withdrawal middleware to Cloudflare Pages project bad-llc.
# Runs on macOS and Linux: portable sed backups, shasum or sha256sum for SHA-256.
# Uses CLOUDFLARE_API_TOKEN when set; otherwise reads CF_PAGES_TOKEN from Infisical.
# SECRETS_PROJECT selects the project, falling back to CASSANDRA_SECRETS_PROJECT.
# With neither project set, secret uses its default project. The token is never printed.
#
# usage: ./deploy.sh            deploys the preview branch: https://preview.bad-llc-ncd.pages.dev
#        ./deploy.sh main       deploys production
#        DEPLOY_DRY_RUN=1 ./deploy.sh main  stages and counts files without secrets/network
#
# This script only uploads files. It never attaches domains or touches DNS: bad.llc carries
# live Proton Mail records (MX, SPF, DKIM, DMARC).
set -euo pipefail

cd "$(dirname "$0")"
branch="${1:-preview}"
# The upload stage is not a checkout, so capture the source commit here.
repo_root="$PWD"
sha="$(git -C "$repo_root" rev-parse HEAD)"
subject="$(git -C "$repo_root" log -1 --format=%s)"
commit_args=(--commit-hash "$sha" --commit-message "$subject")
if [ -n "$(git -C "$repo_root" status --porcelain)" ]; then
  commit_args+=(--commit-dirty=true)
fi

# Cloudflare gives CSS and JS a 4 hour browser cache whatever _headers says, while the page
# itself is never cached. So a deploy publishes a copy whose pages point at each file by the
# hash of its content: changed content is a new URL.
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
# The generated pages are rebuilt from their data first, so a new project, story or work is just
# its JSON file (tests still want the generated pages committed).
python3 tools/works.py >/dev/null
python3 tools/sections.py >/dev/null
python3 tools/withdrawn.py "$stage"
mkdir -p "$stage/public"
cp -R public/. "$stage/public/"
if command -v shasum >/dev/null 2>&1; then
  sha256=(shasum -a 256)
elif command -v sha256sum >/dev/null 2>&1; then
  sha256=(sha256sum)
else
  echo "deploy.sh requires shasum or sha256sum" >&2
  exit 1
fi
for asset in style.css brand/tokens.css brand/brand.css nav.js omen.js duet.js work.js kit/v1/tokens.css kit/v1/footer.css kit/v1/portrait.css kit/v1/portrait-core.js kit/v1/ident/ident.css kit/v1/ident/ident.js; do
  [ -f "public/$asset" ] || continue
  hash="$("${sha256[@]}" "public/$asset" | cut -c1-12)"
  for page in "$stage/public"/*.html "$stage/public"/*/index.html "$stage/public"/*/*/index.html; do
    [ -f "$page" ] || continue
    # 404.html is served at any depth, so it links root-relative: "/style.css".
    sed -i.bak "s|\"\(/\{0,1\}\)$asset\"|\"\1$asset?v=$hash\"|" "$page"
    rm "$page.bak"
  done
done

# The same 4 hour cache hits the duet's clips, stills and atlases (.mp4, .webp), and their
# manifests (JSON, never cached) cannot carry a ?v=: a stale clip played against a fresh still
# (SLRM-1925). So each duet media file goes up under a content-hashed name instead.
python3 tools/stamp_duet.py "$stage/public"

if [ "${DEPLOY_DRY_RUN:-0}" = 1 ]; then
  python3 -c 'import pathlib, sys; p = pathlib.Path(sys.argv[1]); count = sum(f.is_file() for f in p.rglob("*")); print(f"Dry run: staged {count} files in {p}")' "$stage"
  exit 0
fi

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  secrets_project="${SECRETS_PROJECT:-${CASSANDRA_SECRETS_PROJECT:-}}"
  if [ -n "$secrets_project" ]; then
    CLOUDFLARE_API_TOKEN="$(secret get CF_PAGES_TOKEN --project "$secrets_project")"
  else
    CLOUDFLARE_API_TOKEN="$(secret get CF_PAGES_TOKEN)"
  fi
fi
export CLOUDFLARE_API_TOKEN

CLOUDFLARE_ACCOUNT_ID="$(curl -fsS -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones?name=bad.llc" | jq -er '.result[0].account.id')"
export CLOUDFLARE_ACCOUNT_ID

# Wrangler discovers ./functions from its working directory, separately from assets.
# Keep middleware outside public/ so its source is never uploaded as a static asset.
(cd "$stage" && npx --yes wrangler@4 pages deploy ./public --project-name bad-llc --branch "$branch" "${commit_args[@]}")
