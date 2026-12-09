from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF
from reportlab.lib.utils import simpleSplit

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf/Daddy-Muphasa-Performance-Report.pdf'
OUT.parent.mkdir(parents=True,exist_ok=True)
c=canvas.Canvas(str(OUT),pagesize=(595.28,841.89))
c.setTitle('Daddy Muphasa | Artist Performance Report')
c.setAuthor('Daddy Muphasa')
NAVY=HexColor('#102A43'); TEAL=HexColor('#087F8C'); GOLD=HexColor('#D49B28'); MUTED=HexColor('#526779'); LIGHT=HexColor('#EDF3F7')
def txt(x,y,s,size=10,color=NAVY,bold=False):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,s)
def para(s,x,y,width=499,size=10,color=MUTED):
 for line in simpleSplit(s,'Helvetica',size,width):
  txt(x,y,line,size,color);y-=size*1.45
 return y
def start(n,kicker,title,sub):
 c.setFillColor(NAVY);c.rect(0,825,596,17,fill=1,stroke=0)
 txt(48,790,'DADDY MUPHASA',12,bold=True);txt(48,765,kicker.upper(),9,TEAL,True)
 txt(48,731,title,26,bold=True);para(sub,48,708,size=10)
 c.setStrokeColor(LIGHT);c.line(48,57,547,57)
 txt(48,39,'DITTO DATA SNAPSHOT  |  Prepared 17 October 2026',8,MUTED)
 txt(510,39,f'{n} / 5',8,MUTED)
def end():c.showPage()
def bars(rows,x,y,width=330,maxval=None,fmt=lambda v:str(v),height=39):
 maxval=maxval or max(v for _,v in rows)
 for label,value in rows:
  txt(x,y,label,10,bold=True)
  c.setFillColor(LIGHT);c.roundRect(x,y-17,width,7,3,fill=1,stroke=0)
  c.setFillColor(TEAL);c.roundRect(x,y-17,max(1,width*value/maxval),7,3,fill=1,stroke=0)
  txt(x+width+12,y-16,fmt(value),10,bold=True);y-=height
def note(title,body,y):
 txt(48,y,title,12,bold=True);return para(body,48,y-19,size=10)-20

start(1,'Verified performance / collection in progress','Artist performance report','Reporting window: 1 January - 14 October 2026 | First verified Ditto release: 2 September 2026')
for x,value,label in [(48,'1,752','Ditto-reported streams'),(221,'6','Live tracks'),(394,'3','Live releases')]:
 c.setFillColor(LIGHT);c.roundRect(x,587,153,80,8,fill=1,stroke=0)
 txt(x+13,629,value,28,TEAL,True);txt(x+13,606,label,9)
y=550
y=note('The strongest signals', 'Chaos & Order leads cumulative consumption with 687 streams (39.2% of the total). Holy Clout has the highest displayed streams per listener: 6.1, compared with 4.8 for Chaos & Order.',y)
y=note('Recent momentum', 'For 8-14 October, Ditto reports 289 streams and a displayed 20% increase against the previous seven days. Night Sky leads that week with 71 streams; Holy Clout follows with 61.',y)
y=note('Audience concentration', 'Nigeria supplies 86.3% of reported streams. Port Harcourt and Lagos lead the city table. Ages 18-27 represent 81% of the displayed age distribution; the displayed gender split is 93% male and 7% female.',y)
y=note('How to read this report', 'These figures describe the data currently visible in Ditto, not a verified total across every music and social platform. Reporting ends on 14 October, three days before collection. Social insights, website traffic and royalties remain pending.',y)
para('Prepared as a factual artist snapshot for discussions with Effectdistro. No proposed partnership strategy or 90-day support plan is included.',48,145,size=9)
end()

start(2,'Catalogue and listening','Which songs perform best?','Ditto track table | 1 January - 14 October 2026 | Streams are cumulative within this window')
rows=[('Chaos & Order',687),('Holy Clout',446),('Night Sky',235),('Jiggy Deity',164),('Venus(Ridim)',124),('Calypso Evening',96)]
bars(rows,48,660,370,height=45)
txt(48,365,'REPEAT LISTENING',10,TEAL,True)
heads=['Track','Streams','Listeners*','Streams / listener']
xs=[48,283,357,442]
for x,h in zip(xs,heads):txt(x,340,h,9,bold=True)
listeners=[144,73,72,73,40,35];spl=[4.8,6.1,3.3,2.2,3.1,2.7]
for i,((name,v),u,r) in enumerate(zip(rows,listeners,spl)):
 y=315-i*24
 for x,val in zip(xs,[name,str(v),str(u),str(r)]):txt(x,y,val,10)
 c.setStrokeColor(LIGHT);c.line(48,y-9,547,y-9)
para('* Ditto displays unique listeners per track. Listeners overlap across songs, so these values cannot be added to obtain unique artist listeners.',48,156,size=9)
para('Reading: Chaos & Order has the largest measured reach by track; Holy Clout shows the strongest repeat-listening ratio. Night Sky leads the latest observed week. Release age and promotion can affect comparisons; causes have not yet been established.',48,116,size=9)
end()

start(3,'Platform mix and recent activity','Where listening happens','Ditto labels these units as streams. Social-platform units require separate interpretation.')
platforms=[('Spotify',1429),('YouTube',186),('Apple Music',98),('TikTok',28),('Boomplay',10),('Amazon',1)]
bars(platforms,48,658,360,height=45,fmt=lambda v:f'{v:,}  |  {v/1752:.2%}')
txt(48,367,'LATEST OBSERVED WEEK: 8-14 OCTOBER',11,TEAL,True)
for x,val,lab in [(48,'289','Total streams'),(221,'+20%','Ditto comparison'),(394,'71','Night Sky streams')]:
 txt(x,329,val,25,bold=True);txt(x,309,lab,10,MUTED)
para('Weekly platform split: Spotify 235 (81.31%), YouTube 51 (17.65%), Apple Music 3 (1.04%). Ditto shows zero TikTok units for this week; this does not establish zero TikTok video views or sound use.',48,274,size=10)
txt(48,205,'PLAYLIST / STATION ACTIVITY',11,TEAL,True)
para('Ditto lists 69 streams across five named playlist or station rows: New Music Mix 31; Autoplay Station 18; Your Radar Release 14; Your DJ 5; Personal Station 1. This is recorded activity, not evidence of editorial playlist placements.',48,184,size=10)
para('Spotify supplies 81.56% of the cumulative total. The mix is heavily concentrated in one platform. TikTok\'s 28 Ditto units must remain separate from native social views, reach and creations.',48,112,size=9)
end()

start(4,'Audience profile','Who listens - and where?','Ditto Audience view | 1 January - 14 October 2026 | Demographic coverage is not disclosed in this view')
txt(48,658,'DISPLAYED GENDER SPLIT',10,TEAL,True)
d=Drawing(230,185);p=Pie();p.x=12;p.y=4;p.width=158;p.height=158;p.data=[93,7];p.startAngle=90
p.slices[0].fillColor=TEAL;p.slices[1].fillColor=GOLD;p.slices.strokeColor=white;p.slices.strokeWidth=2
d.add(p);renderPDF.draw(d,c,48,468)
txt(48,463,'Male 93%     Female 7%',11,bold=True)
txt(298,658,'DISPLAYED AGE DISTRIBUTION',10,TEAL,True)
bars([('<18',7),('18-22',29),('23-27',52),('28-34',10),('35-44',1),('45-59',0),('60+',0)],298,632,170,maxval=60,fmt=lambda v:f'{v}%',height=26)
txt(48,410,'TOP COUNTRIES BY REPORTED STREAMS',10,TEAL,True)
bars([('Nigeria',1512),('Ghana',58),('United States',42),('United Kingdom',39),('Canada',24)],48,385,355,height=36,fmt=lambda v:f'{v:,}')
txt(48,178,'CITY LEADERS',10,TEAL,True)
para('Port Harcourt: 528 | Lagos: 472 | Abuja: 103 | Benin City: 32 | Onitsha: 24. These are the top five rows shown, not the complete geography.',48,158,size=10)
para('Interpretation: the measured audience is concentrated in Nigeria and young adults. Gender and age percentages are rounded and may not sum to 100%. City shares use a different denominator from total streams, so this report shows city counts only. These demographics must not be assumed to describe TikTok or Instagram followers.',48,108,size=9)
end()

start(5,'Catalogue, evidence and limits','What is verified / what is next','This edition is a Ditto-based snapshot. The full cross-platform artist report remains in collection.')
txt(48,658,'VERIFIED CATALOGUE',10,TEAL,True)
para('Live: Chaos & Order (single), Holy Clout (single), Astronomy (four-track EP). Chaos & Order: 2 September 2026; UPC 5064022820942; ISRC GXLEY2684947. The other release dates remain to be verified.',48,635,size=10)
para('Excluded from live totals: Damascus (processing), Cry Cry Babies (incomplete), SATOSHI NAKAMOTO (incomplete).',48,577,size=10)
txt(48,528,'ADDITIONAL DATA STILL NEEDED',10,TEAL,True)
items=[('Instagram','Public snapshot: 1,123 followers on 17 October. Native reach, engagement, follower growth, demographics and link taps await account Insights.'),('TikTok','Native video analytics, followers, audience geography, watch time and music sound creations remain pending.'),('Website and SmartLinks','papagedon.com/music visits, referral sources and outbound listening-link clicks remain pending analytics access. A click is not a confirmed stream.'),('Other platform dashboards','Spotify for Artists, Apple Music for Artists, YouTube Studio and other available dashboards are needed to verify coverage, saves, discovery and engagement.'),('Royalties and promotion','Royalty statements, reporting periods, paid promotion spend and campaign dates have not yet been collected.')]
y=504
for h,b in items:
 txt(48,y,h,10,bold=True);y=para(b,48,y-16,size=9)-15
txt(48,155,'SOURCES AND METHOD',10,TEAL,True)
para('Authenticated Ditto dashboard: Music; Chaos & Order overview; Analytics Metrics, Tracks, Audience and Playlists. Transcribed from loaded views on 17 October 2026. Public Instagram profile checked the same day. Counts and dates are preserved; calculated shares use 1,752 as the denominator.',48,135,size=8.5)
txt(48,80,'Sources: dashboard.dittomusic.com | instagram.com/daddy_muphasa',8,MUTED)
end();c.save()
print(OUT)
