from __future__ import annotations

import json

from project_auditor.core.domain.models import Issue, ProjectProfile, Severity

_SEVERITY_LEVEL = {Severity.HIGH: "error", Severity.MEDIUM: "warning", Severity.LOW: "note"}


def render_sarif(profile: ProjectProfile, issues: tuple[Issue, ...]) -> str:
    rules = {}
    results = []
    for issue in issues:
        rules.setdefault(
            issue.rule,
            {"id": issue.rule, "defaultConfiguration": {"level": _SEVERITY_LEVEL[issue.severity]}},
        )
        location = {"physicalLocation": {"artifactLocation": {"uri": str(issue.file)}}}
        if issue.line is not None:
            location["physicalLocation"]["region"] = {"startLine": issue.line}
        results.append(
            {
                "ruleId": issue.rule,
                "level": _SEVERITY_LEVEL[issue.severity],
                "message": {"text": issue.message},
                "locations": [location],
            }
        )

    sarif = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "project-auditor",
                        "informationUri": "https://github.com/",
                        "version": "0.1.0",
                        "rules": list(rules.values()),
                    }
                },
                "originalUriBaseIds": {"ROOT": {"uri": f"{profile.root.as_uri()}/"}},
                "results": results,
            }
        ],
    }
    return json.dumps(sarif, indent=2) + "\n"
