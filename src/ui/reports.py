"""Self-contained, branded PDF snapshots from the existing local observations."""
from io import BytesIO
import numpy as np
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from src.ui.components import ROOT


def snapshot_pdf(ticker: str,company: str,description: str,metrics: dict,prices: pd.Series,facts: pd.DataFrame) -> bytes:
    """Render metrics, price history and filing provenance into a two-page PDF."""
    for family,file in [('DIGBody','body-0.ttf'),('DIGBold','body-3.ttf')]:
        if family not in pdfmetrics.getRegisteredFontNames(): pdfmetrics.registerFont(TTFont(family,str(ROOT/'assets/fonts'/file)))
    buffer=BytesIO();c=canvas.Canvas(buffer,pagesize=(612,792));c.setTitle(f'DIG | {ticker} research snapshot');c.setAuthor('DIG Investing')
    c.setFillColor(HexColor('#ffffff'));c.rect(0,0,612,792,fill=1,stroke=0)
    blue=HexColor('#465fff');ink=HexColor('#1d2939');muted=HexColor('#667085');line=HexColor('#e6eaf0')
    def text(x: float,y: float,value: str,size: float=9,bold: bool=False,color=ink) -> None:
        c.setFillColor(color);c.setFont('DIGBold' if bold else 'DIGBody',size);c.drawString(x,y,str(value))
    def finish(page: int) -> None:
        c.setStrokeColor(line);c.line(42,46,570,46)
        text(42,32,'DIG Investing | Research snapshot',7,color=muted);text(535,32,str(page),7,color=muted)
        text(42,20,'Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security.',5.5,color=muted)
    text(42,750,'DIG',22,True,blue);text(42,723,f'{ticker}  /  {company}',19,True)
    text(42,700,description[:105],8,color=muted)
    s=prices.dropna().tail(253)
    text(42,680,f'Adjusted close as of {s.index[-1].date()} | Annual SEC fundamentals | Not a real-time quote',7.5,color=muted)
    text(42,650,f'${s.iloc[-1]:,.2f}',24,True)
    c.setFillColor(HexColor('#f8faff'));c.roundRect(42,508,528,118,7,fill=1,stroke=0)
    low=float(s.min());span=float(s.max()-low) or 1
    points=[(54+i/(len(s)-1)*504,520+(float(value)-low)/span*94) for i,value in enumerate(s)] if len(s)>1 else []
    if points:
        path=c.beginPath();path.moveTo(*points[0])
        for point in points[1:]:path.lineTo(*point)
        c.setStrokeColor(blue);c.setLineWidth(1.2);c.drawPath(path)
    text(42,492,'1-year daily adjusted close',7,color=muted)
    items=list(metrics.items())
    half=(len(items)+1)//2
    for index,(name,value) in enumerate(items):
        column=index//half;row=index%half;x=42+column*276;y=465-row*14
        text(x,y,name,7)
        formatted=f'{value:,.2f}' if pd.notna(value) and np.isfinite(value) else 'N/A'
        c.setFont('DIGBold',7);c.setFillColor(ink);c.drawRightString(x+248,y,formatted)
        c.setStrokeColor(line);c.line(x,y-4,x+250,y-4)
    text(42,90,'Market-cap multiples are proxies using dated SEC shares and adjusted prices.',7,color=muted)
    text(42,77,'Technical indicators describe history; no score is a forecast. See page 2 for filing provenance.',7,color=muted)
    finish(1);c.showPage();c.setFillColor(HexColor('#ffffff'));c.rect(0,0,612,792,fill=1,stroke=0)
    text(42,750,'DIG / Sources & reporting periods',18,True,blue)
    text(42,725,'Annual observations; source tags and filing dates remain attached to the values.',8,color=muted)
    f=facts[facts.ticker==ticker].sort_values(['metric','period']) if not facts.empty else pd.DataFrame()
    y=690
    for row in f.to_dict('records'):
        text(42,y,f'{row["metric"]} | period {row["period"]} | filed {row["filed"]}',9,True)
        text(42,y-14,f'{row["value"]:,.4f} | {row["tag"]}',7,color=muted)
        text(42,y-27,'SEC accession: '+str(row['accession']),7,color=blue)
        url=f'https://www.sec.gov/Archives/edgar/data/{int(row["cik"])}/{str(row["accession"]).replace("-","")}/'
        c.linkURL(url,(42,y-29,400,y-19),relative=0)
        y-=37
        if y<90: finish(2);c.showPage();c.setFillColor(HexColor('#ffffff'));c.rect(0,0,612,792,fill=1,stroke=0);y=735
    if f.empty: text(42,y,'No annual SEC observations are available for this company.',9,color=muted)
    finish(2);c.save()
    return buffer.getvalue()
