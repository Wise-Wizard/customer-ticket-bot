"""
Performance optimization utilities for the Customer Support Copilot application.
"""

import time
import functools
from typing import Any, Callable, Dict, Optional
import streamlit as st
import hashlib
import json

from utils.logging_config import get_logger

logger = get_logger(__name__)

class PerformanceMonitor:
    """Monitor and track performance metrics."""
    
    def __init__(self):
        """Initialize the performance monitor."""
        self.metrics: Dict[str, list] = {}
    
    def time_operation(self, operation_name: str):
        """Context manager to time operations."""
        return TimingContext(self, operation_name)
    
    def record_metric(self, metric_name: str, value: float):
        """Record a performance metric."""
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        
        self.metrics[metric_name].append({
            'value': value,
            'timestamp': time.time()
        })
        
        # Keep only last 100 measurements
        if len(self.metrics[metric_name]) > 100:
            self.metrics[metric_name] = self.metrics[metric_name][-100:]
    
    def get_average(self, metric_name: str, last_n: int = None) -> Optional[float]:
        """Get average value for a metric."""
        if metric_name not in self.metrics:
            return None
        
        values = self.metrics[metric_name]
        if last_n:
            values = values[-last_n:]
        
        if not values:
            return None
        
        return sum(m['value'] for m in values) / len(values)
    
    def get_summary(self) -> Dict[str, Dict[str, float]]:
        """Get performance summary."""
        summary = {}
        
        for metric_name, values in self.metrics.items():
            if values:
                metric_values = [m['value'] for m in values]
                summary[metric_name] = {
                    'count': len(metric_values),
                    'average': sum(metric_values) / len(metric_values),
                    'min': min(metric_values),
                    'max': max(metric_values),
                    'latest': metric_values[-1]
                }
        
        return summary

class TimingContext:
    """Context manager for timing operations."""
    
    def __init__(self, monitor: PerformanceMonitor, operation_name: str):
        """Initialize timing context."""
        self.monitor = monitor
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        """Start timing."""
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End timing and record metric."""
        if self.start_time:
            duration = time.time() - self.start_time
            self.monitor.record_metric(self.operation_name, duration)
            logger.debug(f"{self.operation_name} took {duration:.3f}s")

# Global performance monitor instance
performance_monitor = PerformanceMonitor()

def time_function(operation_name: str = None):
    """Decorator to time function execution."""
    def decorator(func: Callable) -> Callable:
        name = operation_name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with performance_monitor.time_operation(name):
                return func(*args, **kwargs)
        
        return wrapper
    return decorator

class CacheManager:
    """Manage application caching for performance."""
    
    def __init__(self):
        """Initialize cache manager."""
        self.cache: Dict[str, Dict] = {}
        self.cache_stats = {'hits': 0, 'misses': 0}
    
    def get_cache_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """Generate cache key from function name and arguments."""
        # Create a deterministic key from arguments
        key_data = {
            'func': func_name,
            'args': str(args),
            'kwargs': sorted(kwargs.items()) if kwargs else []
        }
        
        key_string = json.dumps(key_data, sort_keys=True, default=str)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, key: str, max_age: float = 3600) -> Optional[Any]:
        """Get value from cache if not expired."""
        if key in self.cache:
            cache_entry = self.cache[key]
            if time.time() - cache_entry['timestamp'] < max_age:
                self.cache_stats['hits'] += 1
                logger.debug(f"Cache hit for key: {key[:10]}...")
                return cache_entry['value']
            else:
                # Expired, remove from cache
                del self.cache[key]
        
        self.cache_stats['misses'] += 1
        logger.debug(f"Cache miss for key: {key[:10]}...")
        return None
    
    def set(self, key: str, value: Any):
        """Set value in cache."""
        self.cache[key] = {
            'value': value,
            'timestamp': time.time()
        }
        
        # Limit cache size
        if len(self.cache) > 1000:
            # Remove oldest entries
            oldest_keys = sorted(
                self.cache.keys(),
                key=lambda k: self.cache[k]['timestamp']
            )[:100]
            
            for old_key in oldest_keys:
                del self.cache[old_key]
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self.cache_stats['hits'] + self.cache_stats['misses']
        hit_rate = (self.cache_stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'cache_size': len(self.cache),
            'hits': self.cache_stats['hits'],
            'misses': self.cache_stats['misses'],
            'hit_rate': hit_rate
        }

# Global cache manager instance
cache_manager = CacheManager()

def cached_function(ttl: float = 3600, use_streamlit_cache: bool = True):
    """
    Decorator to cache function results.
    
    Args:
        ttl: Time to live in seconds
        use_streamlit_cache: Whether to use Streamlit's built-in caching
    """
    def decorator(func: Callable) -> Callable:
        if use_streamlit_cache:
            # Use Streamlit's caching for better integration
            cached_func = st.cache_data(ttl=ttl)(func)
            return time_function()(cached_func)
        else:
            # Use custom caching
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                cache_key = cache_manager.get_cache_key(func.__name__, args, kwargs)
                
                # Try to get from cache
                cached_result = cache_manager.get(cache_key, ttl)
                if cached_result is not None:
                    return cached_result
                
                # Execute function and cache result
                with performance_monitor.time_operation(func.__name__):
                    result = func(*args, **kwargs)
                
                cache_manager.set(cache_key, result)
                return result
            
            return wrapper
    
    return decorator

def optimize_streamlit_performance():
    """Apply Streamlit-specific performance optimizations."""
    # Set page config for better performance
    if 'optimized' not in st.session_state:
        st.session_state.optimized = True
        
        # Configure Streamlit for better performance
        st.set_option('deprecation.showPyplotGlobalUse', False)
        st.set_option('deprecation.showfileUploaderEncoding', False)

class ProgressTracker:
    """Track and display progress for long-running operations."""
    
    def __init__(self, total_items: int, description: str = "Processing"):
        """Initialize progress tracker."""
        self.total_items = total_items
        self.description = description
        self.current_item = 0
        self.start_time = time.time()
        
        # Streamlit components
        self.progress_bar = st.progress(0)
        self.status_text = st.empty()
        self.eta_text = st.empty()
    
    def update(self, item_description: str = ""):
        """Update progress."""
        self.current_item += 1
        progress = self.current_item / self.total_items
        
        # Update progress bar
        self.progress_bar.progress(progress)
        
        # Update status text
        status = f"{self.description}: {self.current_item}/{self.total_items}"
        if item_description:
            status += f" - {item_description}"
        self.status_text.text(status)
        
        # Calculate and display ETA
        if self.current_item > 0:
            elapsed_time = time.time() - self.start_time
            items_per_second = self.current_item / elapsed_time
            remaining_items = self.total_items - self.current_item
            
            if items_per_second > 0:
                eta_seconds = remaining_items / items_per_second
                eta_text = f"ETA: {eta_seconds:.0f}s"
                self.eta_text.text(eta_text)
    
    def complete(self, success_message: str = "Complete!"):
        """Mark progress as complete."""
        self.progress_bar.progress(1.0)
        self.status_text.text(success_message)
        self.eta_text.empty()
        
        # Log completion
        total_time = time.time() - self.start_time
        logger.info(f"{self.description} completed in {total_time:.2f}s")
    
    def cleanup(self):
        """Clean up progress display."""
        self.progress_bar.empty()
        self.status_text.empty()
        self.eta_text.empty()

def show_performance_metrics():
    """Display performance metrics in Streamlit sidebar."""
    with st.sidebar:
        with st.expander("📊 Performance Metrics"):
            # Performance summary
            perf_summary = performance_monitor.get_summary()
            
            if perf_summary:
                for metric_name, stats in perf_summary.items():
                    st.write(f"**{metric_name}:**")
                    st.write(f"- Average: {stats['average']:.3f}s")
                    st.write(f"- Count: {stats['count']}")
                    
                    if stats['count'] > 1:
                        st.write(f"- Range: {stats['min']:.3f}s - {stats['max']:.3f}s")
            
            # Cache statistics
            cache_stats = cache_manager.get_stats()
            if cache_stats['hits'] + cache_stats['misses'] > 0:
                st.write("**Cache Performance:**")
                st.write(f"- Hit rate: {cache_stats['hit_rate']:.1f}%")
                st.write(f"- Cache size: {cache_stats['cache_size']}")
            
            # Clear cache button
            if st.button("🗑️ Clear Cache"):
                cache_manager.clear()
                st.rerun()