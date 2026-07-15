#!/usr/bin/env python3
"""
Validate a foglamp scan.json against the output contract in SKILL.md.

Usage: python3 validate_scan.py path/to/scan.json
Exit code 0 = valid, 1 = invalid (errors printed to stdout).
"""

import json
import re
import sys
from datetime import datetime

ALLOWED_KINDS = {"entry", "cron", "agent", "model", "tool", "store", "external"}

CAPS = {
    "topModels": 3,
    "topTools": 10,
    "topIntegrations": 10,
}
MAX_NODES = 24
MAX_EDGES = 48

LABEL_MAX = 28
SUB_MAX = 40
EDGE_LABEL_MAX = 24
DETAIL_MAX = 200
NAME_MAX = 48
SLUG_MAX = 48
TAGLINE_MAX = 80
GROUP_MAX = 24


def fail(errors, msg):
    errors.append(msg)


def validate(data):
    errors = []

    if data.get("version") != 1:
        fail(errors, f"version must be 1, got {data.get('version')!r}")

    project = data.get("project")
    if not isinstance(project, dict):
        fail(errors, "project must be an object")
        project = {}

    name = project.get("name", "")
    if not name or len(name) > NAME_MAX:
        fail(errors, f"project.name must be 1-{NAME_MAX} chars, got {len(name)}")

    slug = project.get("slug", "")
    if not slug or len(slug) > SLUG_MAX:
        fail(errors, f"project.slug must be 1-{SLUG_MAX} chars, got {len(slug)}")
    elif not re.match(r"^[a-z0-9-]+$", slug):
        fail(errors, f"project.slug must be lowercase-dashed, got {slug!r}")

    tagline = project.get("tagline")
    if tagline is not None and len(tagline) > TAGLINE_MAX:
        fail(errors, f"project.tagline must be <= {TAGLINE_MAX} chars")

    date = project.get("date", "")
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        fail(errors, f"project.date must be YYYY-MM-DD, got {date!r}")

    stats = data.get("stats")
    if not isinstance(stats, dict):
        fail(errors, "stats must be an object")
        stats = {}
    for key in ("agents", "models", "tools", "integrations"):
        if key not in stats or not isinstance(stats[key], int):
            fail(errors, f"stats.{key} must be an integer")

    for list_name, cap in CAPS.items():
        items = data.get(list_name, [])
        if not isinstance(items, list):
            fail(errors, f"{list_name} must be a list")
            continue
        if len(items) > cap:
            fail(errors, f"{list_name} has {len(items)} items, max is {cap}")
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                fail(errors, f"{list_name}[{i}] must be an object")
                continue
            for field in ("id", "label"):
                if not item.get(field):
                    fail(errors, f"{list_name}[{i}] missing '{field}'")
            if len(item.get("label", "")) > LABEL_MAX:
                fail(errors, f"{list_name}[{i}].label exceeds {LABEL_MAX} chars")

    graph = data.get("graph")
    if not isinstance(graph, dict):
        fail(errors, "graph must be an object")
        graph = {}

    nodes = graph.get("nodes", [])
    if not isinstance(nodes, list):
        fail(errors, "graph.nodes must be a list")
        nodes = []
    if len(nodes) > MAX_NODES:
        fail(errors, f"graph.nodes has {len(nodes)} items, max is {MAX_NODES}")

    node_ids = set()
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            fail(errors, f"graph.nodes[{i}] must be an object")
            continue
        node_id = node.get("id")
        if not node_id:
            fail(errors, f"graph.nodes[{i}] missing 'id'")
        elif node_id in node_ids:
            fail(errors, f"duplicate node id: {node_id!r}")
        else:
            node_ids.add(node_id)

        label = node.get("label", "")
        if not label:
            fail(errors, f"graph.nodes[{i}] missing 'label'")
        elif len(label) > LABEL_MAX:
            fail(errors, f"graph.nodes[{i}].label ({label!r}) exceeds {LABEL_MAX} chars")

        kind = node.get("kind")
        if kind not in ALLOWED_KINDS:
            fail(errors, f"graph.nodes[{i}].kind {kind!r} not in {sorted(ALLOWED_KINDS)}")

        sub = node.get("sub")
        if sub is not None and len(sub) > SUB_MAX:
            fail(errors, f"graph.nodes[{i}].sub exceeds {SUB_MAX} chars")

        detail = node.get("detail")
        if detail is not None and len(detail) > DETAIL_MAX:
            fail(errors, f"graph.nodes[{i}].detail exceeds {DETAIL_MAX} chars")

        group = node.get("group")
        if group is not None and len(group) > GROUP_MAX:
            fail(errors, f"graph.nodes[{i}].group exceeds {GROUP_MAX} chars")

    edges = graph.get("edges", [])
    if not isinstance(edges, list):
        fail(errors, "graph.edges must be a list")
        edges = []
    if len(edges) > MAX_EDGES:
        fail(errors, f"graph.edges has {len(edges)} items, max is {MAX_EDGES}")

    for i, edge in enumerate(edges):
        if not isinstance(edge, dict):
            fail(errors, f"graph.edges[{i}] must be an object")
            continue
        from_id, to_id = edge.get("from"), edge.get("to")
        if from_id not in node_ids:
            fail(errors, f"graph.edges[{i}].from {from_id!r} does not reference an existing node")
        if to_id not in node_ids:
            fail(errors, f"graph.edges[{i}].to {to_id!r} does not reference an existing node")
        label = edge.get("label")
        if label is not None and len(label) > EDGE_LABEL_MAX:
            fail(errors, f"graph.edges[{i}].label exceeds {EDGE_LABEL_MAX} chars")

    return errors


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 validate_scan.py path/to/scan.json")
        sys.exit(1)

    path = sys.argv[1]
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Could not read/parse {path}: {e}")
        sys.exit(1)

    errors = validate(data)
    if errors:
        print(f"INVALID — {len(errors)} issue(s):")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    nodes = len(data.get("graph", {}).get("nodes", []))
    edges = len(data.get("graph", {}).get("edges", []))
    print(f"VALID — {nodes} nodes, {edges} edges, project={data['project']['name']!r}")
    sys.exit(0)


if __name__ == "__main__":
    main()
