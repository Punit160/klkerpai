"""Request tracking for cross-system tracing"""

import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from app.utils.logger import get_logger

logger = get_logger(__name__)


class RequestTracker:
    """Track request lifecycle across FastAPI → Laravel → Database"""
    
    def __init__(self):
        self.request_id = str(uuid.uuid4())
        self.start_time = datetime.now(timezone.utc)
        self.operations: Dict[str, Dict[str, Any]] = {}
    
    def start_operation(self, operation_name: str) -> None:
        """Record start of operation"""
        self.operations[operation_name] = {
            "start_time": datetime.now(timezone.utc),
            "status": "in_progress"
        }
        logger.info(
            f"Operation started: {operation_name}",
            extra={"request_id": self.request_id, "operation": operation_name}
        )
    
    def end_operation(self, operation_name: str, success: bool = True, error: Optional[str] = None) -> None:
        """Record end of operation"""
        if operation_name not in self.operations:
            logger.warning(
                f"Ending unknown operation: {operation_name}",
                extra={"request_id": self.request_id}
            )
            return
        
        start = self.operations[operation_name]["start_time"]
        duration = (datetime.now(timezone.utc) - start).total_seconds()
        
        self.operations[operation_name]["end_time"] = datetime.now(timezone.utc)
        self.operations[operation_name]["status"] = "success" if success else "failed"
        self.operations[operation_name]["duration_seconds"] = duration
        
        if error:
            self.operations[operation_name]["error"] = error
        
        log_level = "info" if success else "error"
        log_func = logger.info if success else logger.error
        
        log_func(
            f"Operation ended: {operation_name}",
            extra={
                "request_id": self.request_id,
                "operation": operation_name,
                "duration_seconds": duration,
                "status": "success" if success else "failed",
                "error": error
            }
        )
    
    def get_request_id(self) -> str:
        """Get request ID for logging and tracing"""
        return self.request_id
    
    def get_elapsed_seconds(self) -> float:
        """Get total elapsed time since request start"""
        return (datetime.now(timezone.utc) - self.start_time).total_seconds()
    
    def get_summary(self) -> Dict[str, Any]:
        """Get request summary for logging"""
        total_duration = self.get_elapsed_seconds()
        
        operations_summary = {}
        for op_name, op_data in self.operations.items():
            operations_summary[op_name] = {
                "status": op_data["status"],
                "duration_seconds": op_data.get("duration_seconds"),
                "error": op_data.get("error")
            }
        
        return {
            "request_id": self.request_id,
            "start_time": self.start_time.isoformat(),
            "total_duration_seconds": total_duration,
            "operations": operations_summary
        }


def create_request_tracker() -> RequestTracker:
    """Create new request tracker"""
    tracker = RequestTracker()
    logger.info(
        "Request tracking started",
        extra={"request_id": tracker.request_id}
    )
    return tracker
