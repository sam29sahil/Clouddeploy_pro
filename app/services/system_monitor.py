import psutil


def get_system_stats():

    return {

        "cpu": psutil.cpu_percent(interval=1),

        "memory": psutil.virtual_memory().percent,

        "disk": psutil.disk_usage("/").percent,

        "network_sent": round(
            psutil.net_io_counters().bytes_sent / (1024 * 1024),
            2
        ),

        "network_recv": round(
            psutil.net_io_counters().bytes_recv / (1024 * 1024),
            2
        )

    }