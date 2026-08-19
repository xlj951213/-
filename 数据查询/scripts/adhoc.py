#!/usr/bin/env python3
"""
Adhoc SQL query executor for Berserker platform.
Submit → Poll → Fetch results.

Usage:
    echo "SELECT * FROM t LIMIT 10" | python3 adhoc.py --config path/to/config.json
    echo "SELECT ..." | python3 adhoc.py --config path/to/config.json --engine 12
    echo "SELECT ..." | python3 adhoc.py --config path/to/config.json --submit-only
    python3 adhoc.py --config path/to/config.json --status 108990993
    python3 adhoc.py --config path/to/config.json --result 108990993
    python3 adhoc.py --config path/to/config.json --cancel 108990993

Output: JSON to stdout, progress to stderr.
"""

import sys
import json
import time
import argparse
import urllib.request
import urllib.error


def load_config(path):
    with open(path) as f:
        return json.load(f)


def api_request(url, config, method='GET', data=None):
    headers = {
        'Adhoc-Username': config['username'],
        'Adhoc-Token': config['token'],
        'Content-Type': 'application/json',
    }
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else str(e)
        return {"code": e.code, "msg": error_body}
    except Exception as e:
        return {"code": -1, "msg": str(e)}


def poll_until_done(config, query_id, interval=10, timeout=600):
    base = config['baseUrl']
    elapsed = 0
    names = {1: "SUCCESS", 2: "FAILED", 3: "RUNNING", 4: "QUEUED"}

    while elapsed < timeout:
        resp = api_request(f"{base}/api/adhoc/outer/v2/sql/status/{query_id}", config)
        if resp.get('code') != 200:
            return False, resp

        data = resp.get('data')
        status = data if isinstance(data, int) else (data or {}).get('status')
        sys.stderr.write(f"[{elapsed}s] Query {query_id}: {names.get(status, 'UNKNOWN')}\n")
        sys.stderr.flush()

        if status == 1:
            return True, resp
        if status == 2:
            return False, resp

        time.sleep(interval)
        elapsed += interval

    return False, {"code": -1, "msg": f"Timeout after {timeout}s"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--config', required=True)
    p.add_argument('--engine', type=int, default=15)
    p.add_argument('--submit-only', action='store_true')
    p.add_argument('--status', type=int)
    p.add_argument('--result', type=int)
    p.add_argument('--cancel', type=int)
    p.add_argument('--timeout', type=int, default=600)
    args = p.parse_args()

    config = load_config(args.config)
    base = config['baseUrl']
    out = lambda d: print(json.dumps(d, ensure_ascii=False, indent=2))

    if args.status:
        out(api_request(f"{base}/api/adhoc/outer/v2/sql/status/{args.status}", config))
        return
    if args.result:
        out(api_request(f"{base}/api/adhoc/outer/v2/sql/result/{args.result}", config))
        return
    if args.cancel:
        out(api_request(f"{base}/api/adhoc/outer/v2/sql/cancel/{args.cancel}", config, method='POST'))
        return

    sql = sys.stdin.read().strip()
    if not sql:
        sys.stderr.write("Error: No SQL via stdin\n")
        sys.exit(1)

    # Submit
    resp = api_request(f"{base}/api/adhoc/outer/v2/sql/execute", config, method='POST',
                       data={"sqlCommand": sql, "engineType": args.engine})
    if resp.get('code') != 200:
        out(resp)
        sys.exit(1)

    query_id = resp['data']['queryId']
    sys.stderr.write(f"Query ID: {query_id}\n")

    if args.submit_only:
        out(resp)
        return

    # Poll
    ok, _ = poll_until_done(config, query_id, timeout=args.timeout)
    if not ok:
        out(_)
        sys.exit(1)

    # Fetch
    out(api_request(f"{base}/api/adhoc/outer/v2/sql/result/{query_id}", config))


if __name__ == '__main__':
    main()
