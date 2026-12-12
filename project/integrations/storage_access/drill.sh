#!/bin/sh
set -eu

endpoint=http://storage:9000
bucket=retail-storage-drill
raw=raw/orders.csv
curated=validated/daily-sales.csv
expected_sha=c91504972ab49aeda1545cbf275e46a5c55870bf4e8b7e9af7c3e2db23c6eff6

work=$(mktemp -d)
trap 'rm -f "$work/body" "$work/raw.csv" "$work/daily-sales.csv"; rmdir "$work"' EXIT

request() {
    curl -q --silent --show-error --max-time 10 --noproxy '*' \
        --output "$work/body" --write-out '%{http_code}' "$@"
}

signed_request() {
    credentials=$1
    shift
    request --aws-sigv4 'aws:amz:us-east-1:s3' --user "$credentials" "$@"
}

require_status() {
    label=$1 expected=$2 actual=$3
    if [ "$actual" != "$expected" ]; then
        printf '%s: expected HTTP %s, got %s\n' "$label" "$expected" "$actual" >&2
        cat "$work/body" >&2
        exit 1
    fi
}

require_denied() {
    require_status "$1" 403 "$2"
    if ! grep -q '<Code>AccessDenied</Code>' "$work/body"; then
        printf '%s: expected S3 AccessDenied\n' "$1" >&2
        cat "$work/body" >&2
        exit 1
    fi
    printf '%s: HTTP 403 AccessDenied\n' "$1"
}

seed() {
    admin="$RUSTFS_ACCESS_KEY:$RUSTFS_SECRET_KEY"
    rc alias set lab "$endpoint" "$RUSTFS_ACCESS_KEY" "$RUSTFS_SECRET_KEY"
    rc bucket create --ignore-existing "lab/$bucket"

    printf 'order_id,email\nA-100,shopper@example.invalid\n' > "$work/raw.csv"
    printf 'order_id,gross_sales_cents\nA-100,3000\n' > "$work/daily-sales.csv"
    status=$(signed_request "$admin" --upload-file "$work/raw.csv" "$endpoint/$bucket/$raw")
    require_status "Admin PUT $raw" 200 "$status"
    status=$(signed_request "$admin" --upload-file "$work/daily-sales.csv" "$endpoint/$bucket/$curated")
    require_status "Admin PUT $curated" 200 "$status"

    rc admin policy create lab curated-reader /lab/reader-policy.json
    rc admin user add lab "$STORAGE_READER_KEY" "$STORAGE_READER_SECRET"
    rc admin policy attach lab curated-reader --user "$STORAGE_READER_KEY"

    status=$(signed_request "$admin" "$endpoint/$bucket/$raw")
    require_status "Admin GET $raw" 200 "$status"
    cmp "$work/raw.csv" "$work/body"
    printf 'Admin GET %s: HTTP 200, matches the seeded raw object\n' "$raw"
}

verify() {
    reader="$STORAGE_READER_KEY:$STORAGE_READER_SECRET"
    status=$(signed_request "$reader" "$endpoint/$bucket/$curated")
    require_status "Reader GET $curated" 200 "$status"
    checksum=$(sha256sum < "$work/body")
    actual_sha=${checksum%% *}
    if [ "$actual_sha" != "$expected_sha" ]; then
        printf 'Reader GET %s: expected SHA-256 %s, got %s\n' "$curated" "$expected_sha" "$actual_sha" >&2
        exit 1
    fi
    printf 'Reader GET %s: HTTP 200, %s bytes, SHA-256 %s\n' "$curated" "$(wc -c < "$work/body")" "$expected_sha"

    status=$(signed_request "$reader" "$endpoint/$bucket/$raw")
    require_denied "Reader GET $raw" "$status"
    status=$(request "$endpoint/$bucket/$curated")
    require_denied "Anonymous GET $curated" "$status"
    status=$(signed_request "$reader" "$endpoint/$bucket?list-type=2")
    require_denied 'Reader ListObjectsV2' "$status"
}

case "${1:-}" in
    seed) seed ;;
    verify) verify ;;
    *) printf 'Usage: %s seed|verify\n' "$0" >&2; exit 2 ;;
esac
