import time
import psutil
import asyncio
from typing import Dict, List, Optional
from collections import deque
import json

class SaiAIPerformanceMonitor:
    """Monitor and track saiAI application performance"""
    
    def __init__(self):
        self.start_time = time.time()
        self.metrics_history = deque(maxlen=1000)  # Keep last 1000 metrics
        self.active_requests = {}
        self.performance_data = {
            "cpu_history": deque(maxlen=100),
            "memory_history": deque(maxlen=100),
            "response_times": deque(maxlen=1000),
            "search_times": deque(maxlen=500),
            "error_count": 0,
            "success_count": 0
        }
        
        # Performance thresholds
        self.thresholds = {
            "cpu_warning": 80.0,
            "cpu_critical": 95.0,
            "memory_warning": 80.0,
            "memory_critical": 95.0,
            "response_time_warning": 1000,  # 1 second
            "response_time_critical": 5000,  # 5 seconds
            "search_time_warning": 5000,  # 5 seconds
            "search_time_critical": 10000,  # 10 seconds
        }
    
    def collect_system_metrics(self) -> Dict:
        """Collect current system performance metrics"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            "timestamp": time.time(),
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "memory_used_gb": memory.used / (1024**3),
            "memory_total_gb": memory.total / (1024**3),
            "disk_percent": disk.percent,
            "uptime": time.time() - self.start_time
        }
    
    def record_request_start(self, request_id: str, request_type: str):
        """Record start of a request for performance tracking"""
        self.active_requests[request_id] = {
            "start_time": time.time(),
            "type": request_type,
            "status": "active"
        }
    
    def record_request_end(self, request_id: str, success: bool = True, error: Optional[str] = None):
        """Record end of a request and calculate performance metrics"""
        if request_id not in self.active_requests:
            return
        
        request_data = self.active_requests[request_id]
        duration = time.time() - request_data["start_time"]
        
        # Update counters
        if success:
            self.performance_data["success_count"] += 1
        else:
            self.performance_data["error_count"] += 1
        
        # Record performance metrics
        performance_record = {
            "request_id": request_id,
            "type": request_data["type"],
            "duration_ms": duration * 1000,
            "success": success,
            "error": error,
            "timestamp": time.time(),
            "cpu_at_end": psutil.cpu_percent(),
            "memory_at_end": psutil.virtual_memory().percent
        }
        
        # Add to response times history
        self.performance_data["response_times"].append(performance_record["duration_ms"])
        
        # Remove from active requests
        del self.active_requests[request_id]
        
        return performance_record
    
    def get_performance_summary(self, time_window: int = 300) -> Dict:
        """Get performance summary for the specified time window (seconds)"""
        current_time = time.time()
        cutoff_time = current_time - time_window
        
        # Filter recent metrics
        recent_response_times = [
            rt for rt in self.performance_data["response_times"]
            if rt["timestamp"] > cutoff_time
        ]
        
        recent_system_metrics = [
            m for m in self.metrics_history
            if m["timestamp"] > cutoff_time
        ]
        
        if not recent_response_times:
            return {"error": "No performance data available"}
        
        # Calculate statistics
        response_times = [rt["duration_ms"] for rt in recent_response_times]
        
        avg_response_time = sum(response_times) / len(response_times)
        p95_response_time = self._percentile(response_times, 95)
        p99_response_time = self._percentile(response_times, 99)
        
        # Calculate averages from system metrics
        if recent_system_metrics:
            avg_cpu = sum(m["cpu_percent"] for m in recent_system_metrics) / len(recent_system_metrics)
            avg_memory = sum(m["memory_percent"] for m in recent_system_metrics) / len(recent_system_metrics)
        else:
            avg_cpu = 0
            avg_memory = 0
        
        return {
            "time_window": time_window,
            "total_requests": len(recent_response_times),
            "success_rate": (self.performance_data["success_count"] / 
                          max(1, self.performance_data["success_count"] + self.performance_data["error_count"])) * 100,
            "response_times": {
                "avg_ms": round(avg_response_time, 2),
                "median_ms": round(self._percentile(response_times, 50), 2),
                "p95_ms": round(p95_response_time, 2),
                "p99_ms": round(p99_response_time, 2),
                "min_ms": round(min(response_times), 2),
                "max_ms": round(max(response_times), 2)
            },
            "system_resources": {
                "avg_cpu_percent": round(avg_cpu, 2),
                "avg_memory_percent": round(avg_memory, 2),
                "uptime_seconds": int(time.time() - self.start_time)
            },
            "health_status": self._get_health_status(),
            "alerts": self._check_performance_alerts()
        }
    
    def _percentile(self, data: List[float], percentile: float) -> float:
        """Calculate percentile from data list"""
        if not data:
            return 0.0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        
        if index >= len(sorted_data):
            return sorted_data[-1]
        
        return sorted_data[index]
    
    def _get_health_status(self) -> str:
        """Determine overall system health status"""
        if not self.performance_data["response_times"]:
            return "unknown"
        
        avg_response_time = sum(self.performance_data["response_times"]) / len(self.performance_data["response_times"])
        success_rate = (self.performance_data["success_count"] / 
                      max(1, self.performance_data["success_count"] + self.performance_data["error_count"])) * 100
        
        # Determine health based on metrics
        if (avg_response_time < 500 and success_rate > 95):
            return "excellent"
        elif (avg_response_time < 1000 and success_rate > 90):
            return "good"
        elif (avg_response_time < 2000 and success_rate > 80):
            return "fair"
        else:
            return "poor"
    
    def _check_performance_alerts(self) -> List[Dict]:
        """Check for performance alerts based on current metrics"""
        alerts = []
        
        current_cpu = psutil.cpu_percent()
        current_memory = psutil.virtual_memory().percent
        
        # Check CPU alerts
        if current_cpu > self.thresholds["cpu_critical"]:
            alerts.append({
                "type": "critical",
                "metric": "cpu",
                "value": current_cpu,
                "threshold": self.thresholds["cpu_critical"],
                "message": f"CPU usage critical: {current_cpu:.1f}% > {self.thresholds['cpu_critical']}%"
            })
        elif current_cpu > self.thresholds["cpu_warning"]:
            alerts.append({
                "type": "warning",
                "metric": "cpu",
                "value": current_cpu,
                "threshold": self.thresholds["cpu_warning"],
                "message": f"CPU usage high: {current_cpu:.1f}% > {self.thresholds['cpu_warning']}%"
            })
        
        # Check memory alerts
        if current_memory > self.thresholds["memory_critical"]:
            alerts.append({
                "type": "critical",
                "metric": "memory",
                "value": current_memory,
                "threshold": self.thresholds["memory_critical"],
                "message": f"Memory usage critical: {current_memory:.1f}% > {self.thresholds['memory_critical']}%"
            })
        elif current_memory > self.thresholds["memory_warning"]:
            alerts.append({
                "type": "warning",
                "metric": "memory",
                "value": current_memory,
                "threshold": self.thresholds["memory_warning"],
                "message": f"Memory usage high: {current_memory:.1f}% > {self.thresholds['memory_warning']}%"
            })
        
        # Check response time alerts (from recent data)
        if self.performance_data["response_times"]:
            recent_avg = sum(self.performance_data["response_times"][-10:]) / min(10, len(self.performance_data["response_times"]))
            
            if recent_avg > self.thresholds["response_time_critical"]:
                alerts.append({
                    "type": "critical",
                    "metric": "response_time",
                    "value": recent_avg,
                    "threshold": self.thresholds["response_time_critical"],
                    "message": f"Response time critical: {recent_avg:.0f}ms > {self.thresholds['response_time_critical']}ms"
                })
            elif recent_avg > self.thresholds["response_time_warning"]:
                alerts.append({
                    "type": "warning",
                    "metric": "response_time",
                    "value": recent_avg,
                    "threshold": self.thresholds["response_time_warning"],
                    "message": f"Response time high: {recent_avg:.0f}ms > {self.thresholds['response_time_warning']}ms"
                })
        
        return alerts

class PerformanceCollector:
    """Collects and aggregates performance data from multiple saiAI instances"""
    
    def __init__(self):
        self.instances = {}
        self.global_metrics = {
            "total_requests": 0,
            "total_errors": 0,
            "global_success_rate": 0,
            "average_response_time": 0,
            "system_load": {},
            "timestamp": time.time()
        }
    
    def add_instance_metrics(self, instance_id: str, metrics: Dict):
        """Add metrics from a saiAI instance"""
        self.instances[instance_id] = {
            "metrics": metrics,
            "last_updated": time.time()
        }
        self._update_global_metrics()
    
    def get_global_summary(self) -> Dict:
        """Get global performance summary across all instances"""
        self._update_global_metrics()
        
        return {
            "global_metrics": self.global_metrics,
            "instance_count": len(self.instances),
            "instances": self.instances,
            "recommendations": self._generate_recommendations()
        }
    
    def _update_global_metrics(self):
        """Update aggregated global metrics"""
        if not self.instances:
            return
        
        total_requests = 0
        total_errors = 0
        response_times = []
        
        for instance_data in self.instances.values():
            metrics = instance_data["metrics"]
            total_requests += metrics.get("total_requests", 0)
            total_errors += metrics.get("total_errors", 0)
            response_times.extend(metrics.get("response_times", []))
        
        # Calculate global metrics
        self.global_metrics.update({
            "total_requests": total_requests,
            "total_errors": total_errors,
            "global_success_rate": ((total_requests - total_errors) / max(1, total_requests)) * 100,
            "average_response_time": sum(response_times) / len(response_times) if response_times else 0,
            "last_updated": time.time()
        })
    
    def _generate_recommendations(self) -> List[str]:
        """Generate performance recommendations based on current metrics"""
        recommendations = []
        
        success_rate = self.global_metrics["global_success_rate"]
        avg_response_time = self.global_metrics["average_response_time"]
        
        # Success rate recommendations
        if success_rate < 90:
            recommendations.append("Consider implementing better error handling and retry mechanisms")
        
        if success_rate < 95:
            recommendations.append("Monitor failing requests and optimize error recovery")
        
        # Response time recommendations
        if avg_response_time > 2000:
            recommendations.append("Optimize search algorithms and implement caching")
            recommendations.append("Consider adding load balancing for high traffic")
        
        if avg_response_time > 1000:
            recommendations.append("Profile slow operations and optimize database queries")
            recommendations.append("Implement request queuing for better resource management")
        
        # General recommendations
        recommendations.append("Set up automated performance monitoring and alerting")
        recommendations.append("Regularly review performance metrics and optimize bottlenecks")
        
        return recommendations

# Global performance monitor instance
performance_monitor = SaiAIPerformanceMonitor()
performance_collector = PerformanceCollector()