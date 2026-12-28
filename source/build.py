"""Builds the MSF site twice from one source:
  out/preview  one page, every view behind a #name, "To confirm" tags showing (for review)
  out/live     one file per page, own fonts, sitemap; anything unconfirmed is left out
Edit the facts below, then run: python3 build.py"""
import json, os, re, shutil, html
PHONE1=('07932 387760','+447932387760')
PHONE2=('07725 139109','+447725139109')
PHONE2_OK=False           # the 5 is hard to read in the client's notes
DOMAIN='https://msfprivatehire.co.uk'
EMAIL=ADDRESS=HOURS=LICENCE=PAYMENT=AIRPORTS=KEEP=OWNER=None   # fill in as text once the client confirms
CARS=[dict(img='car.webp',name='Ford Galaxy',alt='MSF’s red Ford Galaxy',text='A roomy people carrier in deep red, for local trips, luggage runs and long distance journeys.',seats=None)]

L=json.load(open('logo.json')); PREVIEW=True
def tag(t): return f'<mark class="todo">To confirm: {t}</mark>' if PREVIEW else ''
def fact(v,ask): return html.escape(v) if v else tag(ask)
def row(label,v,ask): f=fact(v,ask); return f'<div><dt>{label}</dt><dd>{f}</dd></div>' if f else ''
def tel(p,c=''): return f'<a {c} href="tel:{p[1]}">{p[0]}</a>'
def nums(): return f'<div class="nums">{tel(PHONE1)}'+(tel(PHONE2) if PREVIEW or PHONE2_OK else '')+'</div>'+('' if PHONE2_OK else tag('the 5 in the second number'))
def mark(c='mark',fill='currentColor',vb='345 -5 806 806',x=''): return f'<svg class="{c}" viewBox="{vb}" {x} aria-hidden="true"><use href="#lmark" fill="{fill}"/></svg>'
def name(): return f'<svg class="name" viewBox="-5 880 1507 550" role="img" aria-label="MSF Private Hire"><use href="#lname" fill="currentColor"/></svg>'
# icons share the emblem's ring, gaps and stroke weight
G=dict(local='M215 415L400 250L585 415M275 385V570H525V385',air='M400 180V600M400 330L195 455M400 330L605 455M400 555L315 620M400 555L485 620',
sea='M400 285V600M310 355H490M225 440A175 165 0 0 0 575 440M400 285m-42 -42a42 42 0 1 0 84 0a42 42 0 1 0 -84 0',
rail='M275 225H525V505H275ZM275 375H525M330 505L265 610M470 505L535 610',work='M215 335H585V575H215ZM325 335V245H475V335M215 450H585',
school='M400 300V590M400 300C345 245 275 245 205 262V545C275 530 345 535 400 590C455 535 525 530 595 545V262C525 245 455 245 400 300',
hosp='M400 215V585M215 400H585',night='M455 215A190 190 0 1 0 590 455A165 165 0 0 1 455 215Z',far='M255 610L355 200M545 610L445 200M400 610V530M400 455V390M400 325V275')
def icon(k,c='icon'): return f'<svg class="{c}" viewBox="0 0 800 800" aria-hidden="true"><g fill="none" stroke="url(#gold2)" stroke-width="50"><circle cx="400" cy="400" r="373" stroke-dasharray="1121.8 50" transform="rotate(10 400 400)"/><path d="{G[k]}"/></g></svg>'

# slug, icon, name, one line, headline, intro, what to tell us, closing
S=[
('local-journeys','local','Local journeys','Shops, visits and everything close to home.','Local journeys around Gloucester','Shopping, a visit to family, a meal out or an errand across town. Tell us when and where, and a licensed, DBS vetted driver will take you there.',
 ['The pick-up address, with a flat number or gate if there is one','Where you’re going, and any stops on the way','Whether you’d like a return trip, and roughly when','Anything that would make the trip easier, such as room for shopping or a walking frame']),
('airport-transfers','air','Airport transfers','There in time for your flight, and home again after it.','Airport transfers from Gloucester','Start the holiday at your own front door. We’ll agree a pick-up time that suits your flight, and you can book the journey home at the same time.',
 ['The airport and terminal','Your flight time, and the flight number if you have it','How many people and how many cases','Whether you’d like collecting when you land']),
('sea-port-transfers','sea','Sea port transfers','To the ship and back, luggage and all.','Sea port transfers for cruises and ferries','Cruise luggage and train changes don’t mix. We’ll take you and your cases from home to the port, and can bring you back when you dock.',
 ['The port, and the terminal if you know it','Your check-in or boarding time','How many people and how many cases','The date and time you’re due back']),
('train-station-transfers','rail','Train station transfers','To the station, or home from it.','Train station transfers','Whether you’re catching an early train or stepping off a late one, have a car booked and skip the wait outside the station.',
 ['Which station','The time your train leaves or arrives','How many people and how much luggage','A mobile number we can reach you on if the train is late']),
('business-travel','work','Business and corporate travel','Meetings, clients and staff, on time.','Business and corporate travel','A punctual car for meetings, site visits, clients and colleagues, with a professional driver who lets you get on with your day.',
 ['The passenger’s name and mobile number','Pick-up, destination and the time they need to be there','Any further stops or a return journey','Whether it’s a one-off or something regular']),
('school-transport','school','School transport','A licensed, DBS vetted driver for the school run.','School transport you can feel safe about','Handing over the school run takes trust. Our drivers are licensed and DBS vetted, and committed to a safe, dependable service for every journey.',
 ['The school, and its start and finish times','Your child’s age, and any car seat they need','Who will hand over and collect at each end','The days you need, and any other needs we should know about']),
('hospital-appointments','hosp','Hospital appointments','A calm, punctual ride there and back.','Travel to hospital appointments','An appointment is enough to think about without parking as well. We’ll get you there on time, and can agree how you’ll call us for the journey home.',
 ['The hospital, and the department or entrance','Your appointment time','Whether someone is travelling with you','Any help you need getting in or out, or a wheelchair or walking frame to bring']),
('late-night-transport','night','Late night transport','A safe way home when it’s late.','Late night transport home','Plan the journey home before the evening starts. Book ahead and your lift is agreed before you go out.',
 ['Where you’ll be, and the best place to meet','What time you’d like to leave','How many of you there are, and any extra drop-offs','A mobile number that will be switched on']),
('long-distance-journeys','far','Long distance journeys','Door to door, however far you’re going.','Long distance journeys, door to door','Weddings, family visits, moving to university or a trip across the country. Travel from your door to theirs with no changes on the way.',
 ['The full address at both ends','The time you need to arrive','How many people and how much luggage','Whether you’d like to stop on the way, or be brought back']),
]
GO='<a class="btn go" href="@book"{}>Book now</a>'
def form(p): return f'''<form class="trip" id="{p}trip" novalidate>
<label class="wide">Pick-up<input id="{p}from" name="from" autocomplete="off" placeholder="Address or postcode"></label>
<label class="wide">Going to<input id="{p}to" name="to" autocomplete="off" placeholder="Airport, station, address"></label>
<label>Date<input id="{p}date" name="date" type="date"></label><label>Time<input id="{p}time" name="time" type="time"></label>
<label>Passengers<input id="{p}people" name="people" type="number" min="1" max="8" inputmode="numeric" value="1"></label>
<label>Journey<select id="{p}kind" name="kind">{''.join(f'<option>{s[2]}</option>' for s in S)}</select></label>
<label class="wide">Anything else (optional)<input id="{p}notes" name="notes" autocomplete="off" placeholder="Flight number, cases, return trip"></label>
<div class="wide out"><p class="msg" aria-live="polite"></p><p class="err" role="alert" hidden></p>
<a class="btn send" href="sms:{PHONE1[1]}">Text this to MSF</a><small>Opens your messages app. Your booking is agreed once MSF reply.</small></div></form>'''
def bookband(p,h='h2',t='Book your journey'): return f'<section class="book"><div class="in"><div><{h}>{t}</{h}><p class="lead">{"Call either number" if PREVIEW or PHONE2_OK else "Call us"}, or fill in your trip and send it as a text.</p>{nums()}</div>{form(p)}</div></section>'
def fleet(h='h2',btn=True):
    li=''.join(f'<li><div class="pic"><img src="{c["img"]}" width="1500" height="1080" alt="{c["alt"]}"></div><div><h3>{c["name"]}</h3><p>{c["text"]}</p>'+(f'<p class="seats">Up to {c["seats"]} passengers</p>' if c['seats'] else tag('how many passengers it takes'))+f'<p class="act">{GO.format("")}</p></div></li>' for c in CARS)
    return f'<section class="fleet"><div class="in"><{h}>Our fleet</{h}><ul>{li}</ul></div></section>'
def services(h='h2',t='Where can we take you?'): return f'<section class="journeys in"><{h}>{t}</{h}>'+('' if h=='h2' else '<p class="lead">Every journey is booked ahead, with a licensed, DBS vetted driver.</p>')+tag('happy with “Local journeys” in place of “Local taxi services”?')+'<ul>'+''.join(f'<li><a href="@{s[0]}">{icon(s[1])}<span><strong>{s[2]}</strong>{s[3]}</span></a></li>' for s in S)+'</ul></section>'
ABOUT='''<p>At MSF Private Hire – Transport, we pride ourselves on providing dependable, friendly and professional private hire services.</p><p>Our commitment is to ensure every passenger enjoys a safe, comfortable and stress-free journey.</p><p>Whether travelling locally or long distance, we are dedicated to arriving on time, every time.</p>'''
STEPS='''<section class="steps in"><h2>How booking works</h2><ol><li><h3>Tell us your trip</h3><p>Call, or use the booking form to write a text with the details in it.</p></li><li><h3>We reply to agree it</h3><p>Your car is booked once you’ve heard back from us, so you’re never left guessing.</p></li><li><h3>Your driver arrives</h3><p>A licensed, DBS vetted driver collects you at the time agreed.</p></li></ol></section>'''
def service(s):
    slug,ic,nm,line,h,intro,ask=s; i=S.index(s); more=[S[(i+k)%9] for k in (1,2,3)]
    return f'''<section class="top"><div class="in split"><div><h1>{h}</h1><p class="lead">{intro}</p><p class="act"><a class="btn go" href="@book" data-kind="{nm}">Book now</a></p>{tag('which airports to name here') if ic=='air' and not AIRPORTS else (f'<p>{AIRPORTS}</p>' if ic=='air' else '')}</div>{icon(ic,'big')}</div></section>
<section class="tell"><div class="in split"><h2>What to tell us when you book</h2><ul>{''.join(f'<li>{a}</li>' for a in ask)}</ul></div></section>
<section class="more in"><h2>Other journeys</h2><ul>{''.join(f'<li><a href="@{m[0]}">{icon(m[1])}<span><strong>{m[2]}</strong>{m[3]}</span></a></li>' for m in more)}</ul></section>'''
def pages():
    P=[('home','MSF Private Hire | Private hire across Gloucestershire','Reliable, safe and professional private hire in Gloucester and surrounding areas. Airport transfers, local journeys, school and hospital transport. Book by phone or text.',
f'''<section class="hero"><div class="in stage"><div class="words"><h1>Your safety is our priority</h1><p>Reliable, safe and professional private hire across Gloucestershire.</p>{GO.format("")}<a class="also" href="tel:{PHONE1[1]}">or call {PHONE1[0]}</a></div><div class="scene">{mark('halo','url(#gold)')}{mark('wet','url(#gold)','345 560 806 241','preserveAspectRatio="xMidYMax slice"')}</div></div></section>
{fleet()}{services()}{bookband('h-')}
<section class="about"><div class="in split"><h2>Licensed, DBS vetted drivers, on time every time</h2><div>{ABOUT}<p><a href="@about">More about MSF</a></p></div></div></section>'''),
('services','Services | MSF Private Hire, Gloucester','Local journeys, airport and sea port transfers, train stations, business travel, school and hospital transport from Gloucester.',services('h1','Our services')+STEPS),
('fleet','Our fleet | MSF Private Hire, Gloucester','See the car that will collect you when you book with MSF Private Hire in Gloucester.',fleet('h1')+f'''<section class="wide-pic"><img src="detail.webp" width="1320" height="840" alt="Close-up of the Galaxy’s headlight and red paintwork"><div><h2>Room for you and your luggage</h2><p>Tell us how many people and cases are coming when you book, along with any pushchair, wheelchair or walking frame, so we can plan the space.</p></div></section>'''),
('about','About us | MSF Private Hire, Gloucester','Dependable, friendly and professional private hire from licensed, DBS vetted drivers in Gloucester.',f'''<section class="top"><div class="in split"><div><h1>About MSF Private Hire</h1><p class="lead">Whether it’s an airport transfer or a local journey, we provide reliable, comfortable and punctual transport throughout Gloucester and surrounding areas.</p></div>{mark('big','url(#gold)')}</div></section>
<section class="tell"><div class="in split"><h2>Your safety is our priority</h2><p class="say">Our licensed, DBS vetted drivers are committed to providing a safe, professional and dependable service for every journey.</p></div></section>
<section class="about"><div class="in split"><h2>What we promise</h2><div>{ABOUT}</div></div></section>{STEPS}'''),
('book','Book a journey | MSF Private Hire, Gloucester','Book private hire in Gloucester by phone, or fill in your trip and send it as a text.',bookband('b-','h1')+STEPS),
('contact','Contact | MSF Private Hire, Gloucester','Phone numbers and common questions for MSF Private Hire, Gloucester.',f'''<section class="top"><div class="in split"><div><h1>Contact us</h1><p class="lead">The quickest way to reach us is by phone.</p>{nums()}</div><dl>{'<div><dt>Area</dt><dd>Gloucester and surrounding areas</dd></div>'}{row('Email',EMAIL,'email address')}{row('Phone lines open',HOURS,'hours')}{row('Business address',ADDRESS,'postal address')}{row('Operator licence',LICENCE,'licence number and council')}</dl></div></section>
<section class="tell"><div class="in split"><h2>Common questions</h2><div class="faq"><h3>Do I have to book ahead?</h3><p>Yes. Private hire cars can’t be hailed in the street, so every journey is booked before you travel.</p><h3>When is my booking confirmed?</h3><p>Once you’ve heard back from us. Sending a text through this site is a request until we reply.</p><h3>Are your drivers checked?</h3><p>Yes. Our drivers are licensed and DBS vetted.</p>'''+(f'<h3>How can I pay?</h3><p>{fact(PAYMENT,"cash, card or bank transfer")}</p>' if PREVIEW or PAYMENT else '')+'''<h3>Can I book the journey home too?</h3><p>Yes. Mention it when you call, or add it to the booking form under “Anything else”.</p></div></div></section>'''),
('privacy','Privacy | MSF Private Hire, Gloucester','How MSF Private Hire uses your details.',f'''<section class="top text"><div class="in"><h1>Privacy</h1>{tag('MSF to read and approve this whole page')}
<h2>This website</h2><p>We don’t use tracking or advertising cookies. The booking form writes a message on your own device. Nothing you type in it reaches us until you send the text yourself. The company that hosts this website may keep technical logs to keep it secure.</p>
<h2>When you book</h2><p>We use your name, phone number, journey details and anything else you tell us to arrange your trip and carry it out. Private hire operators also have to keep records of bookings and show them to the licensing council or police if asked.</p>
<h2>Who sees it</h2><p>The driver doing your journey, and anyone we’re legally required to give it to. We don’t sell your details.</p>
<h2>How long we keep it</h2><p>{fact(KEEP,'how long booking records are kept') or 'Only for as long as our licence and the law require.'}</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete the details we hold about you. Call {tel(PHONE1)}. If you’re unhappy with our answer you can complain to the <a href="https://ico.org.uk/make-a-complaint/">Information Commissioner’s Office</a>.</p>
{'<h2>Who we are</h2><p>'+fact(OWNER,'legal name of the owner or company')+'</p>' if PREVIEW or OWNER else ''}</div></section>''')]
    return P[:2]+[(s[0],f'{s[2]} | MSF Private Hire, Gloucester',s[5],service(s)) for s in S]+P[2:]
NAV=[('services','Services'),('fleet','Fleet'),('about','About'),('contact','Contact')]
def shell():
    head=f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{''.join(f'<linearGradient id="{i}" x1="{a}" x2="{b}" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="#c9a056"/><stop offset=".5" stop-color="#f1e6a8"/><stop offset="1" stop-color="#c9a056"/></linearGradient>' for i,a,b in (('gold',350,1146),('gold2',0,800)))}<path id="lmark" fill-rule="evenodd" d="{L["mark"]}"/><path id="lname" fill-rule="evenodd" d="{L["msf"]}{L["ph"]}"/></defs></svg>
<header><div class="in"><a class="home" href="@home">{name()}</a><nav aria-label="Main">{''.join(f'<a href="@{a}">{b}</a>' for a,b in NAV)}</nav>{tel(PHONE1,'class="tel"')}<details class="menu"><summary>Menu</summary><div>{''.join(f'<a href="@{a}">{b}</a>' for a,b in [('home','Home')]+NAV+[('book','Book now')])}</div></details></div></header>'''
    foot=f'''<footer><div class="in"><div class="lock">{mark()}{name()}</div><nav aria-label="Footer">{''.join(f'<a href="@{a}">{b}</a>' for a,b in NAV+[('book','Book now'),('privacy','Privacy')])}</nav><p>MSF Private Hire – Transport<br>Gloucester and surrounding areas<br>{tel(PHONE1)}</p></div></footer>
<nav class="bar" aria-label="Quick booking">{tel(PHONE1).replace('>0','>Call 0')}<a href="@book">Book by text</a></nav>'''
    return head,foot
def write(d,f,s): open(f'out/{d}/{f}','w').write(s)
def build():
    global PREVIEW
    css=open('site.css').read(); js=open('site.js').read(); shutil.rmtree('out',ignore_errors=True)
    hot=open('hot.html').read()
    for d in('preview','live'):
        os.makedirs('out/'+d); [shutil.copy(i,'out/'+d) for i in {'car.webp','detail.webp'}|{c['img'] for c in CARS}]
    vp='<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#070707">'
    PREVIEW=True; h,f=shell(); link=lambda s:re.sub(r'href="@([\w-]+)"',r'href="#\1"',s)
    views=''.join(f'<main data-page="{s}"{"" if s=="home" else " hidden"}>{b}</main>' for s,_,_,b in pages())
    write('preview','index.html',link(f'''<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>MSF Private Hire website</title>
<meta name="claude:search" content="Full website preview for MSF Private Hire, a Gloucester private hire firm. Black and gold pages for home, nine services, fleet, about, booking, contact and privacy, with a form that writes a booking text and tags on details still to confirm.">
{vp}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Display&family=Figtree:wght@400..600&display=swap"><style>{css}</style></head><body>{h}{views}{f}<script>{{{js}}}</script>{hot}</body></html>'''))
    PREVIEW=False; h,f=shell(); link=lambda s:re.sub(r'href="@([\w-]+)"',lambda m:'href="'+('/' if m[1]=='home' else '/'+m[1])+'"',s)
    write('live','site.css',open('fonts.css').read()+css); write('live','site.js','{'+js+'}'); [shutil.copy(x,'out/live') for x in os.listdir('.') if x.endswith('.woff2')]
    write('live','icon.svg',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="265 -85 966 966"><rect x="265" y="-85" width="966" height="966" rx="190" fill="#070707"/><path fill="#ecd999" fill-rule="evenodd" d="{L["mark"]}"/></svg>')
    P=pages(); urls=[]
    for s,t,desc,b in P+[('404','Page not found | MSF Private Hire','',f'<section class="top"><div class="in"><h1>That page isn’t here</h1><p class="lead">Try our services, or call {PHONE1[0]}.</p><p class="act"><a class="btn go" href="@services">See our services</a></p></div></section>')]:
        url=DOMAIN+('/' if s=='home' else '/'+s)
        if s!='404': urls.append(url)
        ld=json.dumps({'@context':'https://schema.org','@type':'LocalBusiness','name':'MSF Private Hire – Transport','url':DOMAIN+'/','telephone':PHONE1[1],'areaServed':'Gloucestershire','image':DOMAIN+'/car.webp'},ensure_ascii=False)
        meta='<meta name="robots" content="noindex">' if s=='404' else f'<meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}"><meta property="og:title" content="{html.escape(t)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/share.jpg">'
        nav=link(h)
        if s!='home': nav=nav.replace(f'href="/{s}"',f'href="/{s}" aria-current="page"')
        write('live','index.html' if s=='home' else s+'.html',f'''<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>{html.escape(t)}</title>{meta}{vp}<link rel="icon" href="/icon.svg"><link rel="stylesheet" href="/site.css">{f'<script type="application/ld+json">{ld}</script>' if s=='home' else ''}</head><body>{nav}<main>{link(b)}</main>{link(f)}<script src="/site.js"></script></body></html>''')
    write('live','sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in urls)+'</urlset>')
    write('live','robots.txt',f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    if os.path.exists('share.jpg'): shutil.copy('share.jpg','out/live')
build()
