"""Launch a seed-only demo with Python outbound socket connections blocked."""
import os
import socket
import sys
import tempfile
from pathlib import Path
os.environ['DIG_OFFLINE']='1'
os.environ['DIG_DB']=str(Path(tempfile.mkdtemp(prefix='dig-offline-'))/'dig.db')

def denied(*args,**kwargs):
    """Prevent this Python process from making outgoing connections."""
    raise OSError('Network disabled for offline verification')

socket.socket.connect=denied
socket.create_connection=denied
from streamlit.web import cli
sys.argv=['streamlit','run','app.py','--server.address','127.0.0.1','--server.port','8502']
if __name__=='__main__': cli.main()
