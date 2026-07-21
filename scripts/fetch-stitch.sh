#!/usr/bin/env bash
set -euo pipefail

url="$1"
output="$2"
mkdir -p "$(dirname "$output")"
curl -L --fail --silent --show-error "$url" -o "$output"
