"""Explicitly synthetic teaching inputs, never persisted as researched evidence."""
from src.tour.engine import figure
from content.douglas_script import BANDS,REVISION_NAMES

SAMPLE_VALUES={
    'Advance':[6,10,4,6,6,10,-20],
    'Watch':[1,1,.5,1,1,1,20],
    'Avoid':[-3,-6,-2,-4,-4,-6,35],
    'Possible value trap':[-3,-6,-2,-4,-4,-6,-20],
}


def sample_inputs(verdict,asof):
    return {name:figure(value,'SAMPLE — synthetic teaching inputs',asof,'Sample','FY2027' if name in REVISION_NAMES else 'Sample comparison') for name,value in zip(BANDS,SAMPLE_VALUES[verdict])}
