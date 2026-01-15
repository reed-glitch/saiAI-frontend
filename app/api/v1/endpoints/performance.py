from fastapi import APIRouter, Query, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user
from app.utils.performance_monitor import performance_monitor, performance_collector
from typing import Optional

router = APIRouter()

@router.get("/metrics")
async def get_performance_metrics(
    window_minutes: int = Query(5, ge=1, le=60),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current performance metrics"""
    try:
        # Update performance monitor with latest system metrics
        current_metrics = performance_monitor.collect_system_metrics()
        
        # Get performance summary
        summary = performance_monitor.get_performance_summary(window_minutes * 60)
        
        return {
            "status": "success",
            "current_metrics": current_metrics,
            "performance_summary": summary,
            "monitoring_status": "active",
            "timestamp": current_metrics["timestamp"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.get("/system-health")
async def get_system_health(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get system health status"""
    try:
        current_metrics = performance_monitor.collect_system_metrics()
        health_status = performance_monitor._get_health_status()
        alerts = performance_monitor._check_performance_alerts()
        
        return {
            "status": "success",
            "health_status": health_status,
            "system_resources": {
                "cpu_percent": current_metrics["cpu_percent"],
                "memory_percent": current_metrics["memory_percent"],
                "memory_used_gb": current_metrics.get("memory_used_gb", 0),
                "disk_percent": current_metrics.get("disk_percent", 0),
                "uptime_seconds": current_metrics.get("uptime_seconds", 0)
            },
            "active_alerts": alerts,
            "performance_checks": {
                "response_time_threshold_ms": performance_monitor.thresholds["response_time_warning"],
                "cpu_threshold_percent": performance_monitor.thresholds["cpu_warning"],
                "memory_threshold_percent": performance_monitor.thresholds["memory_warning"],
                "success_rate_target": 95.0
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get health: {str(e)}")

@router.get("/alerts")
async def get_performance_alerts(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current performance alerts"""
    try:
        current_metrics = performance_monitor.collect_system_metrics()
        alerts = performance_monitor._check_performance_alerts()
        
        return {
            "status": "success",
            "alerts": alerts,
            "alert_count": len(alerts),
            "timestamp": current_metrics["timestamp"],
            "alert_types": {
                "critical": [a["type"] for a in alerts if a["type"] == "critical"],
                "warning": [a["type"] for a in alerts if a["type"] == "warning"],
                "info": [a["type"] for a in alerts if a["type"] == "info"]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get alerts: {str(e)}")

@router.get("/recommendations")
async def get_performance_recommendations(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get performance recommendations based on current metrics"""
    try:
        # Get global summary and recommendations
        global_summary = performance_collector.get_global_summary()
        recommendations = global_summary["recommendations"]
        
        # Get current metrics for context-specific recommendations
        current_metrics = performance_monitor.collect_system_metrics()
        
        # Add context-specific recommendations
        if current_metrics["cpu_percent"] > 80:
            recommendations.append("High CPU usage detected. Consider scaling horizontally or optimizing search algorithms.")
        
        if current_metrics["memory_percent"] > 80:
            recommendations.append("High memory usage detected. Consider implementing memory-efficient search algorithms.")
        
        # Categorize recommendations
        categorized_recs = {
            "immediate": [r for r in recommendations if "optimize" in r.lower() or "immediate" in r.lower()],
            "infrastructure": [r for r in recommendations if "load balancing" in r.lower() or "scaling" in r.lower()],
            "monitoring": [r for r in recommendations if "monitoring" in r.lower() or "alerting" in r.lower()],
            "algorithm": [r for r in recommendations if "algorithm" in r.lower() or "search" in r.lower()]
        }
        
        return {
            "status": "success",
            "total_recommendations": len(recommendations),
            "recommendations": recommendations,
            "categorized": categorized_recs,
            "context": {
                "current_cpu": current_metrics["cpu_percent"],
                "current_memory": current_metrics["memory_percent"],
                "performance_score": performance_monitor._get_health_status()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

@router.post("/reset-metrics")
async def reset_performance_metrics(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reset performance monitoring data"""
    try:
        # This would require admin privileges in production
        # For now, just clear the current instance
        performance_monitor.metrics_history.clear()
        performance_monitor.performance_data["response_times"].clear()
        performance_monitor.performance_data["cpu_history"].clear()
        performance_monitor.performance_data["memory_history"].clear()
        performance_monitor.performance_data["success_count"] = 0
        performance_monitor.performance_data["error_count"] = 0
        
        return {
            "status": "success",
            "message": "Performance metrics reset successfully",
            "timestamp": time.time()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset metrics: {str(e)}")

@router.get("/dashboard-stats")
async def get_dashboard_stats(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get statistics for dashboard display"""
    try:
        current_metrics = performance_monitor.collect_system_metrics()
        summary = performance_monitor.get_performance_summary()
        alerts = performance_monitor._check_performance_alerts()
        
        # Calculate uptime
        uptime_hours = int(current_metrics.get("uptime_seconds", 0) / 3600)
        
        return {
            "status": "success",
            "overview": {
                "health_status": summary["health_status"],
                "uptime_hours": uptime_hours,
                "success_rate": summary["response_times"]["success_rate"] if isinstance(summary["response_times"], dict) else 0,
                "active_alerts": len([a for a in alerts if a["type"] in ["critical", "warning"]])
            },
            "performance": {
                "current": {
                    "cpu_percent": current_metrics["cpu_percent"],
                    "memory_percent": current_metrics["memory_percent"],
                    "memory_gb": current_metrics.get("memory_used_gb", 0),
                },
                "averages": {
                    "response_time_ms": summary["response_times"].get("avg_ms", 0) if isinstance(summary["response_times"], dict) else 0,
                    "cpu_percent": summary["system_resources"].get("avg_cpu_percent", 0),
                    "memory_percent": summary["system_resources"].get("avg_memory_percent", 0),
                }
            },
            "trends": {
                "cpu_trend": "stable",  # Would calculate from history
                "memory_trend": "stable",  # Would calculate from history
                "response_time_trend": "stable"  # Would calculate from history
            },
            "alerts": alerts
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard stats: {str(e)}")