from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Callable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DASHBOARD_SNAPSHOT_PATH = PROJECT_ROOT / "public_dashboard" / "index.html"

RuntimeRunner = Callable[[str], Any]
_AUTO_RUNTIME = object()


PLACEHOLDER_RESULT = {
    "IC classification": "Runtime adapter not connected",
    "Evidence state": "Unavailable",
    "Recommendation rights": "NONE",
    "Release state": "Not released",
    "Governed answer": (
        "The AWE runtime adapter is not connected in this environment. "
        "No decision artifact has been produced."
    ),
    "Warning/block/downgrade reason": "Existing governed runtime path could not be loaded.",
}


def _display_value(value: Any) -> str:
    if value is None:
        return "Unavailable"

    enum_name = getattr(value, "name", None)
    if enum_name:
        return str(enum_name)

    enum_value = getattr(value, "value", None)
    if enum_value:
        return str(enum_value)

    return str(value)


def _first_text(*values: Any, default: str = "None reported") -> str:
    for value in values:
        if value:
            return _display_value(value)
    return default


def _runtime_runner() -> RuntimeRunner | None:
    try:
        from tools.awe_runtime_probe import run_full_trace
    except Exception:
        return None

    return run_full_trace


def run_demo_question(
    question: str,
    runtime_runner: RuntimeRunner | None | object = _AUTO_RUNTIME,
) -> dict[str, str]:
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Enter a question before running the demo.")

    runner = (
        _runtime_runner()
        if runtime_runner is _AUTO_RUNTIME
        else runtime_runner
    )
    if runner is None:
        return {"Question": cleaned_question, **PLACEHOLDER_RESULT}

    trace = runner(cleaned_question)
    output_result = getattr(trace, "output_result", None)
    route_result = getattr(trace, "route_result", None)
    permission_result = getattr(trace, "permission_result", None)
    ic3_result = getattr(trace, "ic3_result", None)

    governed_answer = _first_text(
        getattr(output_result, "visible_output_text", None),
        getattr(output_result, "artifact_label", None),
        getattr(output_result, "selected_output", None),
        default="Governed runtime completed without visible answer text.",
    )

    reason = _first_text(
        getattr(output_result, "blocked_reason", None),
        getattr(output_result, "pending_requirement", None),
        getattr(ic3_result, "downgrade_reason", None),
        getattr(ic3_result, "missing_requirement", None),
        getattr(permission_result, "reason", None),
    )

    return {
        "Question": cleaned_question,
        "IC classification": _display_value(
            getattr(route_result, "impact_class", None)
        ),
        "Evidence state": _display_value(
            getattr(output_result, "evidence_status", None)
        ),
        "Recommendation rights": _display_value(
            getattr(output_result, "recommendation_rights", None)
        ),
        "Release state": _display_value(
            getattr(output_result, "release_state", None)
        ),
        "Governed answer": governed_answer,
        "Warning/block/downgrade reason": reason,
    }


def _render_demo_tab() -> None:
    import streamlit as st

    question = st.text_area("User question", height=160)

    if st.button("Run AWE Demo", type="primary"):
        try:
            result = run_demo_question(question)
        except ValueError as exc:
            st.error(str(exc))
            return
        except Exception as exc:
            result = {
                "Question": question.strip(),
                **PLACEHOLDER_RESULT,
                "Warning/block/downgrade reason": (
                    "Governed runtime returned an error before demo output "
                    f"could be displayed: {exc}"
                ),
            }

        st.subheader("Demo Output")
        st.markdown(f"**Question**\n\n{result['Question']}")
        st.markdown(f"**IC classification**\n\n{result['IC classification']}")
        st.markdown(f"**Evidence state**\n\n{result['Evidence state']}")
        st.markdown(
            f"**Recommendation rights**\n\n{result['Recommendation rights']}"
        )
        st.markdown(f"**Release state**\n\n{result['Release state']}")
        st.markdown(f"**Governed answer**\n\n{result['Governed answer']}")
        st.markdown(
            "**Warning/block/downgrade reason**\n\n"
            f"{result['Warning/block/downgrade reason']}"
        )


def _render_dashboard_tab() -> None:
    import streamlit as st
    import streamlit.components.v1 as components

    st.caption("Static AWE dashboard snapshot — demo view only.")

    if not DASHBOARD_SNAPSHOT_PATH.exists():
        st.info("Dashboard snapshot not found. Regenerate/copy public_dashboard/index.html.")
        return

    html_content = DASHBOARD_SNAPSHOT_PATH.read_text(encoding="utf-8")
    components.html(html_content, height=1200, scrolling=True)


def streamlit_app() -> None:
    import streamlit as st

    st.set_page_config(page_title="AWE External Demo", page_icon="AWE")
    st.title("AWE External Demo")
    st.warning("Demo mode — not a final decision artifact.")

    tab_demo, tab_dashboard = st.tabs(["Run AWE Demo", "AWE Dashboard"])

    with tab_demo:
        _render_demo_tab()

    with tab_dashboard:
        _render_dashboard_tab()

    st.divider()
    st.caption("No gold answers exposed")
    st.caption("No source loading in demo unless enabled by governed runtime")
    st.caption("No registry/inventory mutation")


if __name__ == "__main__":
    streamlit_app()
