"""Download and persist the seven FRED seed series."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.fred import get_fred,SERIES
from src.data.cache import SEED
for name in SERIES:
    series,status=get_fred(name,True)
    if len(series): series.rename('value').rename_axis('date').to_csv(SEED/f'{name}.csv')
    print(name,len(series),status)
