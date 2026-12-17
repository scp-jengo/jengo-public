"""
Approval Workflow

Multi-step approval process for actions requiring review.

Workflow:
1. Action requires approval (from policy evaluation)
2. Create approval request
3. Send to approvers
4. Collect approvals/rejections
5. Timeout if not resolved
6. Execute or reject based on responses
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum


class ApprovalStatus(Enum):
    """Approval request status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ApproverResponse(Enum):
    """Individual approver response"""
    APPROVE = "approve"
    REJECT = "reject"
    ABSTAIN = "abstain"


@dataclass
class ApproverDecision:
    """Decision from a single approver"""
    approver: str
    response: ApproverResponse
    reasoning: str
    timestamp: datetime


@dataclass
class ApprovalRequest:
    """
    Approval request for an action.

    Tracks who needs to approve, their decisions, and timeout.
    """
    request_id: str
    action: Dict[str, Any]
    rule_name: str
    policy_name: str
    approvers: List[str]
    timeout_hours: int
    created_at: datetime = field(default_factory=datetime.now)
    status: ApprovalStatus = ApprovalStatus.PENDING
    decisions: List[ApproverDecision] = field(default_factory=list)
    resolution_reasoning: str = ""

    def __post_init__(self):
        """Calculate expiry time"""
        self.expires_at = self.created_at + timedelta(hours=self.timeout_hours)

    def is_expired(self) -> bool:
        """Check if request has timed out"""
        return datetime.now() > self.expires_at

    def has_all_responses(self) -> bool:
        """Check if all approvers have responded"""
        responded = {d.approver for d in self.decisions}
        return set(self.approvers) == responded

    def get_pending_approvers(self) -> List[str]:
        """Get list of approvers who haven't responded"""
        responded = {d.approver for d in self.decisions}
        return [a for a in self.approvers if a not in responded]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "request_id": self.request_id,
            "rule_name": self.rule_name,
            "policy_name": self.policy_name,
            "approvers": self.approvers,
            "timeout_hours": self.timeout_hours,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "status": self.status.value,
            "decisions": [
                {
                    "approver": d.approver,
                    "response": d.response.value,
                    "reasoning": d.reasoning,
                    "timestamp": d.timestamp.isoformat(),
                }
                for d in self.decisions
            ],
            "resolution_reasoning": self.resolution_reasoning,
            "pending_approvers": self.get_pending_approvers(),
        }


class ApprovalWorkflow:
    """
    Manages approval workflows.

    Tracks approval requests, collects decisions, and resolves outcomes.
    """

    def __init__(self):
        self.requests: Dict[str, ApprovalRequest] = {}
        self.request_counter = 0

    def create_request(
        self,
        action: Dict[str, Any],
        rule_name: str,
        policy_name: str,
        approvers: List[str],
        timeout_hours: int = 24,
    ) -> ApprovalRequest:
        """
        Create a new approval request.

        Args:
            action: The action requiring approval
            rule_name: Name of rule that triggered approval
            policy_name: Name of policy
            approvers: List of approver identifiers
            timeout_hours: Hours until timeout (default 24)

        Returns:
            ApprovalRequest object
        """
        self.request_counter += 1
        request_id = f"approval_{self.request_counter}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        request = ApprovalRequest(
            request_id=request_id,
            action=action,
            rule_name=rule_name,
            policy_name=policy_name,
            approvers=approvers,
            timeout_hours=timeout_hours,
        )

        self.requests[request_id] = request
        return request

    def submit_decision(
        self,
        request_id: str,
        approver: str,
        response: ApproverResponse,
        reasoning: str = "",
    ) -> ApprovalRequest:
        """
        Submit an approver's decision.

        Args:
            request_id: ID of approval request
            approver: Approver identifier
            response: Approve/Reject/Abstain
            reasoning: Explanation for decision

        Returns:
            Updated ApprovalRequest

        Raises:
            ValueError: If request not found or already resolved
        """
        if request_id not in self.requests:
            raise ValueError(f"Approval request {request_id} not found")

        request = self.requests[request_id]

        if request.status != ApprovalStatus.PENDING:
            raise ValueError(f"Approval request {request_id} already resolved: {request.status.value}")

        if approver not in request.approvers:
            raise ValueError(f"Approver {approver} not in approvers list")

        # Check if approver already responded
        if any(d.approver == approver for d in request.decisions):
            raise ValueError(f"Approver {approver} already submitted decision")

        # Add decision
        decision = ApproverDecision(
            approver=approver,
            response=response,
            reasoning=reasoning,
            timestamp=datetime.now(),
        )
        request.decisions.append(decision)

        # Check if we can resolve
        self._check_resolution(request)

        return request

    def _check_resolution(self, request: ApprovalRequest) -> None:
        """
        Check if approval request can be resolved.

        Resolution conditions:
        - Any REJECT = immediate rejection
        - All APPROVE = approval
        - Timeout = timeout
        - All responded (mix of approve/abstain) = approval if no rejects
        """
        # Check timeout
        if request.is_expired():
            request.status = ApprovalStatus.TIMEOUT
            request.resolution_reasoning = "Approval request timed out"
            return

        # Count responses
        approvals = sum(1 for d in request.decisions if d.response == ApproverResponse.APPROVE)
        rejections = sum(1 for d in request.decisions if d.response == ApproverResponse.REJECT)
        abstains = sum(1 for d in request.decisions if d.response == ApproverResponse.ABSTAIN)

        # Any rejection = immediate rejection
        if rejections > 0:
            request.status = ApprovalStatus.REJECTED
            rejectors = [d.approver for d in request.decisions if d.response == ApproverResponse.REJECT]
            request.resolution_reasoning = f"Rejected by: {', '.join(rejectors)}"
            return

        # All approvers responded
        if request.has_all_responses():
            if approvals > 0:
                # At least one approval, no rejections = approved
                request.status = ApprovalStatus.APPROVED
                request.resolution_reasoning = f"Approved by {approvals}/{len(request.approvers)} approvers"
            else:
                # All abstained
                request.status = ApprovalStatus.TIMEOUT
                request.resolution_reasoning = "All approvers abstained"

    def get_request(self, request_id: str) -> Optional[ApprovalRequest]:
        """Get approval request by ID"""
        return self.requests.get(request_id)

    def get_pending_requests(self) -> List[ApprovalRequest]:
        """Get all pending approval requests"""
        return [
            r for r in self.requests.values()
            if r.status == ApprovalStatus.PENDING and not r.is_expired()
        ]

    def get_pending_for_approver(self, approver: str) -> List[ApprovalRequest]:
        """
        Get pending requests for a specific approver.

        Args:
            approver: Approver identifier

        Returns:
            List of pending approval requests where approver hasn't responded
        """
        pending = []
        for request in self.get_pending_requests():
            if approver in request.get_pending_approvers():
                pending.append(request)
        return pending

    def cancel_request(self, request_id: str, reason: str = "") -> ApprovalRequest:
        """
        Cancel an approval request.

        Args:
            request_id: ID of request to cancel
            reason: Reason for cancellation

        Returns:
            Cancelled ApprovalRequest

        Raises:
            ValueError: If request not found or already resolved
        """
        if request_id not in self.requests:
            raise ValueError(f"Approval request {request_id} not found")

        request = self.requests[request_id]

        if request.status != ApprovalStatus.PENDING:
            raise ValueError(f"Approval request {request_id} already resolved: {request.status.value}")

        request.status = ApprovalStatus.CANCELLED
        request.resolution_reasoning = f"Cancelled: {reason}"

        return request

    def check_timeouts(self) -> List[ApprovalRequest]:
        """
        Check all pending requests for timeouts.

        Returns:
            List of requests that timed out
        """
        timed_out = []

        for request in self.get_pending_requests():
            if request.is_expired():
                request.status = ApprovalStatus.TIMEOUT
                request.resolution_reasoning = "Approval request timed out"
                timed_out.append(request)

        return timed_out
