"""Method teaching integrity, navigation, saving and incomplete-data boundaries."""
from datetime import date
import json
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from content.method_steps import STEPS,BANDS,REVISION_NAMES
from src.tour.engine import market_label,market_snapshot,figure,score_sector,revisions,relative_strength,catalyst_check,screen_checks,valuation
from src.tour.records import save_progress,load_progress,read_records
from src.tour.panel import summary_markdown
from src.tour.state import FILES


def test_market_boundaries_and_stale_guard():
    assert market_label(101,100,19)==('Green',1.)
    assert market_label(99,100,21)==('Red',.5)
    for close,sma,vix in [(100,100,19),(101,100,20),(99,100,19),(101,100,21)]:assert market_label(close,sma,vix)[0]=='Yellow'
    assert market_label(101,100,19,True)==('Incomplete',None)
    assert market_label(None,100,19)==('Incomplete',None)
    dates=pd.bdate_range('2025-01-01',periods=210)
    prices=pd.DataFrame({'SPY':range(100,310)},index=dates)
    vix=pd.Series(19.,index=dates[:-1])
    snap=market_snapshot(prices,vix,dates[-1].date())
    assert snap['as_of']==str(dates[-1].date()) and snap['close']==309
    assert snap['vix_as_of']==str(dates[-2].date())
    assert market_snapshot(prices,vix,date(2030,1,1))['label']=='Incomplete'


def test_score_never_averages_missing_and_bands_are_exact():
    m={n:figure(5,'test','2026-11-30') for n in BANDS};m['Forward P/E premium (%)']['value']=-15
    result=score_sector(m)
    assert result['verdict']=='Advance' and result['valuation']==5
    assert result['final']==pytest.approx(.4*result['forecast']+.4*result['performance']+.2*5)
    for name in BANDS:
        missing={k:dict(v) for k,v in m.items()};missing[name]['value']=None
        assert score_sector(missing)['final'] is None
        assert score_sector(missing)['verdict']=='Incomplete'
    m['EPS revision 30d (%)']['value']=-1;m['Revenue revision 30d (%)']['value']=-1
    assert score_sector(m)['verdict']=='Possible value trap'


def test_revision_period_and_nonpositive_base():
    row={'Measurement':REVISION_NAMES[0],'Old estimate':1.,'Current estimate':1.1,'Old FY':'FY2027','Current FY':'FY2027','Old date':'2026-10-31','As-of':'2026-11-30','Source':'manual source'}
    assert revisions([row])[row['Measurement']]['value']==pytest.approx(10)
    assert revisions([row],'2026-11-29')[row['Measurement']]['value'] is None
    assert valuation(15,10,'source','2026-11-30','FY2027',True,'2026-11-29')['value'] is None
    assert revisions([{**row,'Current FY':'2027'}])[row['Measurement']]['value']==pytest.approx(10)
    for change in [{'Old FY':'FY2028'},{'Old FY':'NTM','Current FY':'NTM'},{'Source':' '},{'Old estimate':0.},{'Old estimate':-1.},{'Source':''},{'Old date':'2025-01-01'}]:
        value=revisions([{**row,**change}])[row['Measurement']]
        assert value['value'] is None
    assert revisions([{**row,'Old estimate':-1.}])[row['Measurement']]['dollar_change']==pytest.approx(2.1)
    assert valuation(-2,10,'x','2026-11-30','same',True)['value'] is None


def test_same_dates_relative_strength_and_catalysts():
    index=pd.bdate_range('2026-01-01',periods=80)
    prices=pd.DataFrame({'XLK':range(100,180),'SPY':range(100,180)},index=index)
    assert all(x['value']==pytest.approx(0) for x in relative_strength(prices,'XLK',index[-1]).values())
    assert 'outside thesis' in catalyst_check('2027-01-02','2026-12-01','2027-01-01')
    assert catalyst_check('2027-01-01','2026-12-01','2027-01-01')=='Within planned holding period'
    checks=screen_checks([], 'Yellow','General profitable business')
    assert all(x['Status']=='Incomplete' for x in checks)
    checks=screen_checks([], 'Red','REITs')
    assert any(x['Status']=='Not applicable to this business type' for x in checks)


def test_progress_records_and_markdown():
    answers={'2':{'research_date':'2026-11-30'},'19':{'assessment':'Needs more evidence'}}
    save_progress('test',19,answers,records=[('rotation_log','market',{'value':None,'source':'not available'})])
    saved=load_progress();assert saved['step']==19 and saved['answers']==answers
    assert read_records('test')['rotation_log'][0]['value'] is None
    text=summary_markdown(answers)
    assert 'Needs more evidence' in text and 'Price is not built' in text and '2026-11-30' in text


@pytest.mark.parametrize('n',range(1,21))
def test_every_coach_step_and_skip(n):
    page=FILES[STEPS[n-1]['page']]
    app=AppTest.from_file(page)
    app.session_state['tour_active']=True
    app.session_state['tour_step']=n
    app.session_state['tour_answers']={'2':{'research_date':'2026-11-30','purchase_date':'2026-12-01','sale_date':'2027-03-01'}}
    app.session_state['tour_completed']=False
    app.session_state['tour_skipped']=False
    app.session_state['tour_run_id']='step-test'
    app.session_state['tour_has_draft']=True
    app.session_state['tour_last_saved']=[]
    app.run(timeout=30)
    assert not app.exception
    assert any('douglas-title' in m.value and STEPS[n-1]['title'] in m.value for m in app.markdown)
    if n==6:
        checks=next(d.value for d in app.dataframe if 'Check' in d.value.columns)
        assert checks.loc[checks.Check=='Cash reserve','Result'].iloc[0].startswith('Incomplete')
    assert app.button(key='tour_skip').label=='Skip to workspace'
    app.button(key='tour_skip').click().run(timeout=30)
    assert not app.exception and not app.session_state['tour_active']
    assert load_progress()['skipped']


def test_opening_has_no_dates_and_back_preserves_answers():
    app=AppTest.from_file('app.py').run(timeout=30)
    app.session_state['tour_active']=True;app.session_state['tour_step']=2
    app.session_state['tour_answers']['2']['sale_date']='2027-06-01'
    app.run(timeout=30)
    assert not app.date_input
    app.button(key='tour_back').click().run()
    assert app.session_state['tour_answers']['2']['sale_date']=='2027-06-01'
    app.button(key='tour_skip').click().run()
    later=AppTest.from_file('app.py').run(timeout=30)
    later.button(key='tour_resume').click().run()
    assert later.session_state['tour_answers']['2']['sale_date']=='2027-06-01'


def test_null_manual_metadata_and_mismatched_years_are_incomplete():
    from src.tour.engine import valid_source
    assert not valid_source({'Source':None,'Period':None,'As-of':'not a date'})
    assert not valid_source({'Source':'x','Period':'NTM','As-of':''})
    m={n:figure(5,'manual','2026-11-30',period='FY2027') for n in BANDS}
    m['EPS revision 90d (%)']['period']='FY2028'
    assert score_sector(m)['verdict']=='Incomplete'


def test_record_replacement_removes_deleted_events_without_losing_draft():
    a={'2':{'research_date':'2026-11-30'}}
    save_progress('run',17,a,records=[('catalyst_calendar','0',{'Event':'Old draft'})])
    save_progress('run',20,a,replace_tables=['catalyst_calendar'])
    assert read_records('run')['catalyst_calendar']==[]
    assert load_progress()['answers']==a


def test_reit_framework_masks_ordinary_earnings_multiple():
    app=AppTest.from_file('pages/6_Screener.py').run(timeout=30)
    app.session_state['tour_active']=True;app.session_state['tour_step']=15
    app.run(timeout=30)
    next(s for s in app.selectbox if s.label=='Candidate for manual checks').select('PLD').run()
    assert not app.exception
    frames=[d.value for d in app.dataframe if 'P/E' in d.value.columns]
    assert frames and (frames[0]['P/E']=='Not applicable to this business type').all()


def test_sector_detail_follows_guided_sector():
    app=AppTest.from_file('pages/2_Sectors.py').run(timeout=30)
    app.session_state['tour_active']=True;app.session_state['tour_step']=9
    app.session_state['tour_answers']={'7':{'sector':'XLK'},'2':{'research_date':'2026-11-30'}}
    app.run(timeout=30)
    assert not app.exception
    assert next(s for s in app.selectbox if s.label=='Sector').value=='XLK'


def test_replay_clears_previous_phase_notification():
    app=AppTest.from_file('app.py').run(timeout=30)
    app.session_state['tour_completed']=True
    app.session_state['tour_last_saved']=[('rotation_log','market',{'old':True})]
    app.run(timeout=30)
    app.button(key='tour_replay').click().run()
    assert not app.exception
    assert app.session_state['tour_step']==1
    assert app.session_state['tour_last_saved']==[]


def test_complete_performance_does_not_create_a_partial_final():
    m={'Relative strength 1M (pp)':figure(3,'prices','2026-11-27'),'Relative strength 3M (pp)':figure(5,'prices','2026-11-27')}
    score=score_sector(m)
    assert score['performance']==4 and score['forecast'] is None and score['valuation'] is None
    assert score['verdict']=='Incomplete' and score['final'] is None
    del m['Relative strength 1M (pp)']
    assert score_sector(m)['performance'] is None


def test_sample_scenarios_are_explicit_and_do_not_modify_real_evidence():
    from src.tour.examples import SAMPLE_VALUES,sample_inputs
    for verdict in SAMPLE_VALUES:
        sample=sample_inputs(verdict,'2026-11-30')
        assert score_sector(sample)['verdict']==verdict
        assert all(v['kind']=='Sample' and 'SAMPLE' in v['source'] for v in sample.values())
    app=AppTest.from_file('pages/2_Sectors.py').run(timeout=30)
    app.run(timeout=30)  # Let empty manual-entry defaults settle before comparing evidence.
    original=json.dumps(app.session_state['tour_answers']['sectors'],sort_keys=True)
    app.toggle(key='sector_sample_example').set_value(True).run()
    assert not app.exception
    assert json.dumps(app.session_state['tour_answers']['sectors'],sort_keys=True)==original
    assert any('based on sample estimates, not live data' in m.value for m in app.markdown)
