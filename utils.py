import json
from datetime import datetime

def export_statistics(spider, items_count: int):
    """Export des statistiques de scraping (JSON)."""
    stats = {
        'spider_name': spider.name,
        'items_count': int(items_count),
        'completion_time': datetime.now().isoformat(),
        'status': 'completed'
    }
    filename = f"data/exports/{spider.name}_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    return filename
