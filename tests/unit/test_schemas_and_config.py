"""Unit tests for shared schemas and sandbox configuration."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

import pytest
from pydantic import ValidationError

from po_copilot.config import MissingConfigError, SandboxViolationError, Settings, require_env_var
from po_copilot.schemas import (
    AgentHandoffEnvelope,
    ApprovalDecision,
    DecisionAction,
    InventoryRecord,
    MESRecord,
    PORecord,
    ProposalStatus,
    ProposalVersion,
    SOPCitation,
    SOPStatus,
    SourceSnapshot,
    TMSRecord,
)


def _sample_snapshot() -> SourceSnapshot:
    return SourceSnapshot(
        po=PORecord(
            po_id="PO-1042",
            sku="CARTON-BOX",
            item_name="Carton Box",
            ordered_qty=100,
            received_qty=0,
            source_version="v1",
        ),
        inventory=InventoryRecord(
            sku="CARTON-BOX",
            item_name="Carton Box",
            on_hand_qty=70,
            as_of=datetime(2027, 1, 7, 8, 0, tzinfo=timezone.utc),
            source_version="v1",
        ),
        mes=MESRecord(
            sku="CARTON-BOX",
            recent_daily_consumption=[24, 30, 36],
            daily_capacity=40,
            source_version="v1",
        ),
        tms=TMSRecord(
            po_id="PO-1042",
            delivery_status="Delayed",
            original_delivery_date=date(2027, 1, 6),
            confirmed_new_delivery_date=None,
            source_version="v1",
        ),
        source_version="v1",
    )


def test_normal_proposal_and_mes_average() -> None:
    snap = _sample_snapshot()
    assert snap.mes.avg_daily_demand == 30.0

    proposal = ProposalVersion(
        proposal_id="PROP-001",
        version=1,
        po_id="PO-1042",
        created_by="buyer_1",
        source_snapshot=snap,
        sop_citations=[
            SOPCitation(
                sop_id="SOP-LATE",
                title="Late Delivery Handling",
                version="v1",
                section="Section 2",
                status=SOPStatus.ACTIVE,
                excerpt="Contact the supplier to confirm a new delivery date and log the issue for the planner.",
            )
        ],
        recommended_action="Request partial delivery of 50 units on the morning of 2027-01-09.",
        notification_draft="Please confirm the revised delivery schedule for PO-1042.",
    )
    assert proposal.status == ProposalStatus.DRAFT
    assert proposal.source_snapshot.tms.confirmed_new_delivery_date is None


def test_reject_without_reason_is_blocked() -> None:
    with pytest.raises(ValidationError):
        ApprovalDecision(action=DecisionAction.REJECT, planner_id="planner_1", reason="   ")

    valid_reject = ApprovalDecision(
        action=DecisionAction.REJECT,
        planner_id="planner_1",
        reason="Missing supplier confirmation for partial shipment.",
    )
    assert valid_reject.action == DecisionAction.REJECT


def test_a2a_handoff_requires_trace_and_version() -> None:
    env = AgentHandoffEnvelope(
        trace_id="trace-1042",
        po_id="PO-1042",
        source_version="v1",
        sender="production_planning",
        receiver="scenario_planning",
    )
    assert env.trace_id == "trace-1042"

    with pytest.raises(ValidationError):
        AgentHandoffEnvelope(
            trace_id="",
            po_id="PO-1042",
            source_version="v1",
            sender="a",
            receiver="b",
        )


def test_output_sandbox_blocks_source_dir_and_traversal(tmp_path: Path) -> None:
    settings = Settings.from_env(project_root=tmp_path)
    allowed = settings.resolve_output_path("PROP-001-v1.md")
    assert allowed == (tmp_path / "data" / "outputs" / "PROP-001-v1.md").resolve()

    with pytest.raises(SandboxViolationError):
        settings.resolve_output_path("../source/seed_data.json")

    with pytest.raises(SandboxViolationError):
        settings.resolve_output_path(tmp_path / "data" / "source" / "sop_late_v1.pdf")


def test_require_env_var_reports_name_without_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(MissingConfigError) as exc_info:
        require_env_var("OPENAI_API_KEY")
    assert "OPENAI_API_KEY" in str(exc_info.value)
