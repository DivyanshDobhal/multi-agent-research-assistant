from __future__ import annotations


def append_trace(state: dict, agent: str, summary: str, output_preview: str) -> list[dict]:
    traces = list(state.get("agent_traces", []))
    traces.append(
        {
            "agent": agent,
            "summary": summary,
            "output_preview": output_preview[:500].strip(),
        }
    )
    return traces
