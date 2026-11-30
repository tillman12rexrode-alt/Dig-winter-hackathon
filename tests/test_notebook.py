from datetime import date
from content.douglas_script import lines_for_step,OPENING,DATES_MOMENT,NOTEBOOK_HANDOFF
from src.data import notebook


def test_silent_dates_use_trading_day_not_weekend_or_holiday():
    assert notebook.default_dates(date(2026,11,25))=={'research_date':'2026-11-25','purchase_date':'2026-11-27','sale_date':'2026-12-25'}
    assert notebook.default_dates(date(2026,12,24))['purchase_date']=='2026-12-28'


def test_notebook_deduplicates_unchanged_but_keeps_reversals_and_sources():
    notebook.record('Candidates','AAPL',{'decision':'Pass','reason':'Missing estimates'},'User research','2026-11-30')
    notebook.record('Candidates','AAPL',{'decision':'Pass','reason':'Missing estimates'},'User research','2026-11-30')
    assert len(notebook.entries())==1
    notebook.record('Candidates','AAPL',{'decision':'Research further'},'User research','2026-11-30')
    notebook.record('Candidates','AAPL',{'decision':'Pass','reason':'Missing estimates'},'User research','2026-11-30')
    assert len(notebook.entries())==3
    export=notebook.markdown()
    assert 'Missing estimates' in export and 'Research further' in export and 'User research' in export
    assert all(e['recorded_at'] and e['source'] and e['as_of'] for e in notebook.entries())


def test_every_bubble_has_a_word_budget_and_set_pieces_are_preserved():
    for n in range(1,21):assert all(0<len(b['text'].split())<=45 for b in lines_for_step(n))
    assert len(OPENING)==10 and len(DATES_MOMENT)==8 and len(NOTEBOOK_HANDOFF)==7
    assert 'Hey. I\'m Douglas.' in lines_for_step(1)[0]['text']


def test_summary_exports_candidate_decision_rows():
    from src.tour.panel import summary_markdown
    text=summary_markdown({'16':{'candidate_decisions':[{'Ticker':'AAPL','Decision':'Pass','Reason':'Missing estimates'}]}})
    assert 'Missing estimates' in text and 'AAPL' in text


def test_flights_are_unique_capped_and_do_not_restart_on_back():
    from src.ui.douglas import claim_flight,NUMBER_TARGETS
    answers={}
    assert not claim_flight(answers,'method_work')
    for target in NUMBER_TARGETS.values():
        assert claim_flight(answers,target)
        assert not claim_flight(answers,target)
    assert len(answers['_douglas_flights'])==5
    assert not claim_flight(answers,'anything_else')


def test_financial_chart_ranges_include_observations_not_only_fitted_line(monkeypatch):
    import plotly.graph_objects as go
    import streamlit as st
    from src.ui.components import chart
    monkeypatch.setattr(st,'plotly_chart',lambda *args,**kwargs:None)
    fig=go.Figure(go.Scatter(y=[10.,100.,30.],mode='markers'))
    fig.add_scatter(y=[20.,30.,40.],mode='lines')
    chart(fig)
    assert fig.layout.yaxis.range[0]<10 and fig.layout.yaxis.range[1]>100
    basket=go.Figure(go.Scatter(y=[9500.,12000.],fill='tozeroy'))
    chart(basket)
    assert 0<basket.layout.yaxis.range[0]<9500 and basket.layout.yaxis.range[1]>12000
