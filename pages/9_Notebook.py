"""A permanent dated record, including ideas passed over and prior decisions."""
import streamlit as st
from src.ui.components import header,footer
from src.ui.notebook import date_editor,entry_label,render_entry
from src.data import notebook
header('Research notebook','Record the decision and its reason before you know the outcome.')
with st.container(key='research_notebook'):
    st.download_button('Export notebook',notebook.markdown(),file_name='DIG-research-notebook.md',mime='text/markdown')
    tabs=st.tabs(['Dates','Market read','Sector work','Candidates','Open questions','Timeline'])
    with tabs[0]:date_editor()
    saved=notebook.entries()
    for tab,section in zip(tabs[1:-1],['Market read','Sector work','Candidates','Open questions']):
        with tab:
            latest={e['key']:e for e in saved if e['section']==section}
            if not latest:st.info('No entries yet. Add a note from any screen, or continue the method.')
            for e in latest.values():
                with st.expander(entry_label(e)+' · '+e['as_of']):render_entry(e)
    with tabs[-1]:
        if not saved:st.info('Your first recorded decision will appear here.')
        for e in reversed(saved):
            with st.expander(e['recorded_at']+' · '+e['section']+' / '+entry_label(e)):
                st.caption('As of '+e['as_of']+' · Source: '+e['source']);st.json(e['payload'])
footer()
