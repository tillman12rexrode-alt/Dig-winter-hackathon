"""Download the small fixed universe of public SEC annual observations."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.sec import get_fundamentals
from src.data.cache import SEED
frame,status=get_fundamentals(True)
if not frame.empty: frame.to_csv(SEED/'fundamentals.csv',index=False)
print(status);print(f'{len(frame)} observations; {frame.ticker.nunique() if len(frame) else 0} companies')
