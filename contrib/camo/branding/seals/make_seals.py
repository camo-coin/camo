# CAMO: draws the Seal mascots (original art; blocky robots in ghillie suits). Run: python3 make_seals.py
# Writes seal-<name>.svg for all 11 Seals and seal-<name>-peek.svg (head + hands on an edge, for the website's
# peeking Seals) into the current folder; copy them to website/assets/seals/. Same seeds -> same pictures; the first three
# (watch, code, scout) are unchanged from Nov 25.
import math, random
greens=['#3E5236','#4A5E3E','#56693F','#647A45','#728A4E','#5B5233','#6B6038','#3A4A30']
AMBER='#F58A1F'; AMBER_HI='#FFC27A'; MINT='#7FD3A0'; MINT_HI='#D8F5D0'  # AMBER = blaze orange (Dec 2026; was #E0A63A / #FFD27A)
# accent, highlight, body tint, name, seed. Order = roster order.
SEALS={
    'command':('#F2C14E','#FFF0B8','#7E7A5E','Seal Command',1100),
    'watch':  (AMBER,AMBER_HI,'#7C8B6A','Seal Watch',7717),
    'code':   (MINT,MINT_HI,'#6E8579','Seal Code',1337),
    'scout':  (AMBER,AMBER_HI,'#857A5C','Seal Scout',2026),
    'ledger': ('#5ED6C1','#D2FFF6','#6C8278','Seal Ledger',640000),
    'vault':  ('#B9C7D6','#F2F7FC','#6F7B80','Seal Vault',8350),
    'harbor': ('#8CCBF2','#E2F4FF','#6A7F86','Seal Harbor',19740),
    'forge':  ('#FF8A4C','#FFD7B8','#80705A','Seal Forge',4096),
    'market': ('#A6E35F','#E9FFC8','#71845E','Seal Market',1215),
    'echo':   ('#F27BB5','#FFD6EA','#7D7068','Seal Echo',3333),
    'quantum':('#A98BFF','#E6DCFF','#6E6C84','Seal Quantum',2112),
}
ink='#1A2219'
def strands(P, box, inside, n, lmin=10, lmax=24, sway=0):
    st=[]
    for _ in range(n):
        x=random.uniform(box[0],box[2]); y=random.uniform(box[1],box[3])
        if not inside(x,y): continue
        L=random.uniform(lmin,lmax); a=math.radians(90+sway+random.uniform(-22,22)); b=random.uniform(-6,6)
        x2=x+L*math.cos(a); y2=y+L*math.sin(a)
        st.append((y,f'<path d="M{x:.1f} {y:.1f} Q{(x+x2)/2+b:.1f} {(y+y2)/2:.1f} {x2:.1f} {y2:.1f}" stroke="{random.choice(greens)}" stroke-width="{random.uniform(2.4,4.2):.1f}" stroke-linecap="round" fill="none"/>'))
    for _,s in sorted(st): P(s)
def limb(P, px, py, a1, a2, l1, l2, width, fill, joint, end):
    """Upper piece from (px,py) at angle a1 (0 = straight down, + swings left), lower piece bent a2 more at the
    elbow/knee, then `end` (hand or foot) at the tip. Ball joints at shoulder/hip and elbow/knee."""
    P(f'<g transform="rotate({a1} {px} {py})">')
    P(f'<rect x="{px-width/2}" y="{py}" width="{width}" height="{l1+6}" rx="{width*0.3:.0f}" fill="{fill}" stroke="{ink}" stroke-width="4"/>')
    P(f'<g transform="rotate({a2} {px} {py+l1})">')
    P(f'<rect x="{px-width/2+2}" y="{py+l1-4}" width="{width-4}" height="{l2+4}" rx="{width*0.3:.0f}" fill="{fill}" stroke="{ink}" stroke-width="4"/>')
    end(px, py+l1+l2)
    P('</g>')
    P(f'<circle cx="{px}" cy="{py+l1}" r="{width*0.42:.0f}" fill="{joint}" stroke="{ink}" stroke-width="4"/>')
    P('</g>')
    P(f'<circle cx="{px}" cy="{py}" r="{width*0.5:.0f}" fill="{joint}" stroke="{ink}" stroke-width="4"/>')

# pose table: (body dx, dy, tilt), legs (L upper, L lower, R upper, R lower), arms (L upper, L lower, R upper, R lower)
# angles: 0 = hanging straight down, + swings to the picture's left, - to the right (forward).
POSE={
    'watch':  (6,0,-6,(26,34,-34,28),(40,-55,-100,-12)),     # stride; right arm points ahead, left arm swings
    'code':   (0,4,0,(12,-4,-12,4),(70,-100,-40,-62)),       # planted; left hand swipes, right hand on the screen
    'scout':  (0,22,-8,(38,48,-64,80),(42,-62,-95,-70)),     # crouch-run; right hand holds the spyglass
    'command':(0,0,0,(14,-6,-14,6),(28,-118,-152,-14)),      # stands tall, right arm raised: "move out"
    'ledger': (0,4,0,(10,-2,-10,2),(34,-112,-62,-58)),       # inspects a coin held up in front
    'vault':  (0,10,0,(30,-24,-30,24),(26,-96,-12,-62)),     # wide guard stance behind the shield
    'harbor': (6,0,-4,(24,30,-30,26),(36,-50,-128,6)),       # walks ahead holding the lantern high
    'forge':  (0,12,-4,(28,-20,-34,26),(52,-80,-168,-26)),   # hammer swung overhead
    'market': (0,4,0,(12,-4,-12,4),(150,-30,-20,-66)),       # tablet in one hand, other arm raised: prices going up
    'echo':   (0,6,4,(14,-6,-18,10),(22,-40,-62,-20)),       # listening: dish held out toward the sound
    'quantum':(0,0,0,(12,-6,-12,6),(40,-118,-66,-64)),       # both hands cupping a glowing qubit
}

def seal(kind):
    acc,hi,body,name,seed=SEALS[kind]
    random.seed(seed); o=[]; P=o.append
    P('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 600" width="480" height="600">')
    P(f'<title>{name}: a blocky CAMO watch-team robot in a ghillie suit, in action</title>')
    P(f'''<defs><radialGradient id="g-{kind}"><stop offset="0" stop-color="{hi}"/><stop offset="0.45" stop-color="{acc}"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>
<linearGradient id="m-{kind}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C9D0BF"/><stop offset="1" stop-color="#5E6A5F"/></linearGradient>
<linearGradient id="b-{kind}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{body}"/><stop offset="1" stop-color="#3F4A3A"/></linearGradient></defs>''')
    G=f'url(#g-{kind})'; M=f'url(#m-{kind})'; B=f'url(#b-{kind})'
    hand=lambda x,y: P(f'<rect x="{x-21}" y="{y-6}" width="42" height="36" rx="12" fill="{M}" stroke="{ink}" stroke-width="4"/>')
    foot=lambda x,y: P(f'<rect x="{x-26}" y="{y-8}" width="52" height="24" rx="6" fill="#2A3326" stroke="{ink}" stroke-width="4"/>')
    dx,dy,tilt,(lL1,lL2,lR1,lR2),(aL1,aL2,aR1,aR2)=POSE[kind]
    cx=240+dx
    # effects behind the figure
    if kind=='watch':
        for i,r in enumerate((60,92,124)):
            P(f'<path d="M{cx+52+r*0.25:.0f} {58-r*0.55:.0f} A{r} {r} 0 0 1 {cx+52+r*0.25:.0f} {58+r*0.55:.0f}" stroke="{acc}" stroke-width="{5-i}" fill="none" opacity="{0.9-0.25*i:.2f}" stroke-linecap="round"/>')
        for y in (300,330,360):
            P(f'<line x1="{cx-150}" y1="{y}" x2="{cx-104}" y2="{y}" stroke="#4A5E4E" stroke-width="5" stroke-linecap="round"/>')
    if kind=='code':
        for gx,gy,t,sz,rot in ((70,120,'{ }',30,-14),(400,110,'01',24,10),(420,250,'&lt;/&gt;',26,-8),(60,300,'#',30,12),(392,430,';',30,0)):
            P(f'<text x="{gx}" y="{gy}" font-family="monospace" font-weight="700" font-size="{sz}" fill="{acc}" opacity="0.75" transform="rotate({rot} {gx} {gy})">{t}</text>')
    if kind=='scout':
        for i in range(9):
            x=random.uniform(20,140); y=random.uniform(150,470); a=random.uniform(0,180)
            P(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="12" ry="5" transform="rotate({a:.0f} {x:.0f} {y:.0f})" fill="{random.choice(greens[2:5])}"/>')
            P(f'<line x1="{x+18:.0f}" y1="{y:.0f}" x2="{x+44:.0f}" y2="{y:.0f}" stroke="#4A5E4E" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
    if kind=='command':   # rays behind, rank chevrons
        for i in range(16):
            a=math.radians(i*22.5+6); r1,r2=150,236
            P(f'<line x1="{240+r1*math.cos(a):.0f}" y1="{250+r1*math.sin(a):.0f}" x2="{240+r2*math.cos(a):.0f}" y2="{250+r2*math.sin(a):.0f}" stroke="{acc}" stroke-width="{6 if i%2 else 3}" stroke-linecap="round" opacity="0.35"/>')
        for i in range(3):
            P(f'<path d="M48 {430+i*22} L78 {412+i*22} L108 {430+i*22}" stroke="{acc}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>')
    if kind=='ledger':    # floating coins
        for i in range(8):
            x=random.uniform(28,140); y=random.uniform(120,480); r=random.uniform(10,18)
            P(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.0f}" ry="{r*0.9:.0f}" fill="none" stroke="{acc}" stroke-width="3.5" opacity="0.6"/>')
            P(f'<text x="{x:.0f}" y="{y+r*0.38:.0f}" text-anchor="middle" font-family="sans-serif" font-weight="800" font-size="{r*1.05:.0f}" fill="{acc}" opacity="0.6">C</text>')
    if kind=='vault':     # combination-dial rings
        for i,r in enumerate((178,206)):
            P(f'<circle cx="240" cy="300" r="{r}" fill="none" stroke="{acc}" stroke-width="{3-i}" opacity="0.35" stroke-dasharray="{8+4*i} 10"/>')
    if kind=='harbor':    # waves along the bottom
        for i,y in enumerate((548,568,588)):
            P(f'<path d="M0 {y} Q40 {y-14} 80 {y} T160 {y} T240 {y} T320 {y} T400 {y} T480 {y}" stroke="{acc}" stroke-width="{4-i}" fill="none" opacity="{0.6-0.15*i:.2f}"/>')
    if kind=='forge':     # sparks
        for i in range(16):
            a=random.uniform(0,2*math.pi); r=random.uniform(30,96); x=330+r*math.cos(a); y=60+r*math.sin(a)
            P(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+9*math.cos(a):.0f}" y2="{y+9*math.sin(a):.0f}" stroke="{random.choice((acc,hi))}" stroke-width="4" stroke-linecap="round"/>')
    if kind=='market':    # candlesticks
        x=34
        for o_,c_ in ((360,330),(330,346),(346,300),(300,284),(284,250),(250,262),(262,214)):
            up=c_<o_; top=min(o_,c_); h=abs(o_-c_)
            P(f'<line x1="{x+7}" y1="{top-14}" x2="{x+7}" y2="{top+h+14}" stroke="{acc if up else "#C96A5A"}" stroke-width="3" opacity="0.75"/>')
            P(f'<rect x="{x}" y="{top}" width="14" height="{max(h,4)}" fill="{acc if up else "#C96A5A"}" opacity="0.75"/>')
            x+=20
    if kind=='echo':      # incoming sound waves
        for i,r in enumerate((40,70,100,130)):
            P(f'<path d="M{70+i*4} {170-r*0.5:.0f} A{r} {r} 0 0 0 {70+i*4} {170+r*0.5:.0f}" stroke="{acc}" stroke-width="{5-i}" fill="none" opacity="{0.85-0.18*i:.2f}" stroke-linecap="round" transform="translate({140-r} 0)"/>')
    if kind=='quantum':   # orbits and particles
        for a in (0,60,120):
            P(f'<ellipse cx="240" cy="300" rx="214" ry="70" transform="rotate({a} 240 300)" fill="none" stroke="{acc}" stroke-width="2.5" opacity="0.35"/>')
        for i in range(10):
            P(f'<circle cx="{random.uniform(20,460):.0f}" cy="{random.uniform(60,560):.0f}" r="{random.uniform(2.5,5):.1f}" fill="{hi}" opacity="0.7"/>')
    P(f'<g transform="translate({dx} {dy}) rotate({tilt} 240 330)">')
    # legs from the hips
    J='#2A3326'
    limb(P,214,414,lL1,lL2,64,58,40,B,J,lambda x,y: foot(x,y))
    limb(P,266,414,lR1,lR2,64,58,40,B,J,lambda x,y: foot(x,y))
    P(f'<rect x="186" y="400" width="108" height="28" rx="8" fill="#2A3326" stroke="{ink}" stroke-width="4"/>')
    # back arm (left side of picture) with its item
    def item_L(x,y):
        hand(x,y)
        if kind=='command':   # radio
            P(f'<rect x="{x-12}" y="{y+18}" width="24" height="40" rx="5" fill="#2A3326" stroke="{ink}" stroke-width="3"/><line x1="{x+6}" y1="{y+56}" x2="{x+6}" y2="{y+80}" stroke="#8E9888" stroke-width="4" stroke-linecap="round"/><circle cx="{x+6}" cy="{y+82}" r="4" fill="{acc}"/>')
        if kind=='ledger':    # magnifying glass
            P(f'<line x1="{x}" y1="{y+22}" x2="{x}" y2="{y+52}" stroke="#2A3326" stroke-width="8" stroke-linecap="round"/><circle cx="{x}" cy="{y+72}" r="22" fill="{hi}" fill-opacity="0.25" stroke="{M}" stroke-width="7"/>')
        if kind=='vault':     # key
            P(f'<circle cx="{x}" cy="{y+40}" r="12" fill="none" stroke="{acc}" stroke-width="6"/><line x1="{x}" y1="{y+52}" x2="{x}" y2="{y+90}" stroke="{acc}" stroke-width="6" stroke-linecap="round"/><path d="M{x} {y+76} L{x+12} {y+76} M{x} {y+86} L{x+9} {y+86}" stroke="{acc}" stroke-width="5" stroke-linecap="round"/>')
    limb(P,170,268,aL1,aL2,50,46,30,B,J,item_L)
    # torso + cape + badge
    P(f'<path d="M168 262 Q170 250 186 250 L294 250 Q310 250 312 262 L296 404 L184 404 Z" fill="{B}" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>')
    P(f'<path d="M206 330 L274 330" stroke="{ink}" stroke-width="3" opacity="0.35"/>')
    P('<path d="M148 248 Q240 214 332 248 L316 318 Q240 336 164 318 Z" fill="#2F3D2A"/>')
    sway=-14 if kind in ('watch','scout','harbor','forge') else 0   # cape blows back when moving
    strands(P,(140,226,340,330),lambda x,y: 232<y<330 and abs(x-240)<92-(y-232)*0.25,330,sway=sway)
    if kind=='command':   # gold epaulettes
        for ex in (156,290):
            P(f'<rect x="{ex}" y="240" width="34" height="16" rx="5" fill="{acc}" stroke="{ink}" stroke-width="3"/>')
            for i in range(4):
                P(f'<line x1="{ex+5+i*8}" y1="256" x2="{ex+5+i*8}" y2="266" stroke="{acc}" stroke-width="3" stroke-linecap="round"/>')
    P('<g transform="translate(240 362)">')
    P(f'<path d="M0 -30 L26 -20 L23 10 Q18 28 0 37 Q-18 28 -23 10 L-26 -20 Z" fill="#121A15" stroke="{acc}" stroke-width="3.5"/>')
    S=f'stroke="{acc}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    badge={
        'watch':f'<path d="M-16 3 L-7 3 L-3 -10 L3 15 L7 3 L16 3" {S}/>',
        'code':f'<path d="M-8 -9 L-15 3 L-8 15 M8 -9 L15 3 L8 15 M4 -12 L-4 18" {S}/>',
        'scout':f'<circle cx="-3" cy="-1" r="10" fill="none" stroke="{acc}" stroke-width="3.5"/><line x1="4" y1="6" x2="13" y2="17" stroke="{acc}" stroke-width="4.5" stroke-linecap="round"/>',
        'command':f'<path d="M0 -15 L4.4 -4.5 L15.7 -4.5 L6.6 2.5 L10 13.6 L0 6.8 L-10 13.6 L-6.6 2.5 L-15.7 -4.5 L-4.4 -4.5 Z" fill="{acc}" stroke="{acc}" stroke-width="1.5" stroke-linejoin="round"/>',
        'ledger':f'<ellipse cx="0" cy="10" rx="12" ry="4.5" {S}/><ellipse cx="0" cy="2" rx="12" ry="4.5" {S}/><ellipse cx="0" cy="-6" rx="12" ry="4.5" {S}/>',
        'vault':f'<rect x="-11" y="-2" width="22" height="18" rx="3" {S}/><path d="M-6 -2 L-6 -8 Q0 -16 6 -8 L6 -2" {S}/><circle cx="0" cy="7" r="2" fill="{acc}"/>',
        'harbor':f'<circle cx="0" cy="-12" r="4" {S}/><path d="M0 -8 L0 15 M-8 -3 L8 -3 M-13 6 Q-10 15 0 15 Q10 15 13 6" {S}/>',
        'forge':f'<path d="M-13 -6 Q0 -16 13 -6 M0 -11 L0 15" {S}/>',
        'market':f'<path d="M-14 12 L-5 2 L1 7 L13 -9 M6 -9 L13 -9 L13 -2" {S}/>',
        'echo':f'<path d="M-10 -8 A12 12 0 0 1 -10 12 M-3 -13 A18 18 0 0 1 -3 17 M4 -18 A24 24 0 0 1 4 22" {S} transform="translate(2 -2)"/>',
        'quantum':f'<ellipse cx="0" cy="2" rx="15" ry="6" {S}/><ellipse cx="0" cy="2" rx="15" ry="6" {S} transform="rotate(60 0 2)"/><ellipse cx="0" cy="2" rx="15" ry="6" {S} transform="rotate(-60 0 2)"/><circle cx="0" cy="2" r="2.5" fill="{acc}"/>',
    }[kind]
    P(badge)
    P('</g>')
    # neck + head
    P(f'<rect x="220" y="236" width="40" height="24" fill="#2A3326" stroke="{ink}" stroke-width="4"/>')
    P(f'<rect x="172" y="112" width="136" height="128" rx="22" fill="{M}" stroke="{ink}" stroke-width="4"/>')
    P(f'<rect x="188" y="150" width="104" height="66" rx="14" fill="#0B0F0C" stroke="{ink}" stroke-width="3"/>')
    if kind=='watch':
        P(f'<circle cx="244" cy="183" r="34" fill="{G}" opacity="0.8"/><circle cx="244" cy="183" r="21" fill="#0B0F0C" stroke="{acc}" stroke-width="4"/>')
        P(f'<circle cx="250" cy="183" r="9" fill="{hi}"/><circle cx="254" cy="178" r="3" fill="#fff" opacity="0.9"/>')
    elif kind=='code':
        for ex,d in ((218,1),(262,-1)):
            P(f'<circle cx="{ex}" cy="186" r="20" fill="{G}" opacity="0.7"/>')
            P(f'<path d="M{ex+6*d} 175 L{ex-6*d} 186 L{ex+6*d} 197" stroke="{hi}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    elif kind=='scout':
        P(f'<circle cx="218" cy="183" r="18" fill="{G}" opacity="0.8"/><rect x="208" y="180" width="22" height="8" rx="4" fill="{hi}"/>')  # squinting eye
    elif kind=='command':   # leader's visor
        P(f'<rect x="196" y="170" width="88" height="26" rx="13" fill="{G}" opacity="0.9"/><rect x="202" y="177" width="76" height="12" rx="6" fill="{hi}"/>')
    elif kind=='ledger':    # one eye behind a monocle
        P(f'<circle cx="220" cy="184" r="12" fill="{G}"/><circle cx="220" cy="184" r="5" fill="{hi}"/>')
        P(f'<circle cx="262" cy="182" r="22" fill="{G}" opacity="0.6"/><circle cx="262" cy="182" r="18" fill="none" stroke="{M}" stroke-width="5"/><circle cx="262" cy="182" r="7" fill="{hi}"/>')
        P(f'<path d="M280 192 Q296 214 288 236" stroke="{acc}" stroke-width="2.5" fill="none" stroke-dasharray="3 3"/>')
    elif kind=='vault':     # square guard eyes
        for ex in (218,262):
            P(f'<rect x="{ex-14}" y="170" width="28" height="26" rx="4" fill="{G}"/><rect x="{ex-7}" y="177" width="14" height="12" rx="2" fill="{hi}"/>')
    elif kind=='harbor':    # lamp eye with a bright ring
        P(f'<circle cx="244" cy="183" r="32" fill="{G}" opacity="0.85"/><circle cx="244" cy="183" r="20" fill="none" stroke="{hi}" stroke-width="5"/><circle cx="244" cy="183" r="9" fill="#fff" opacity="0.95"/>')
    elif kind=='forge':     # welding goggles
        P(f'<rect x="192" y="174" width="96" height="16" rx="8" fill="#2A3326"/>')
        for ex in (218,262):
            P(f'<circle cx="{ex}" cy="182" r="17" fill="#0B0F0C" stroke="{M}" stroke-width="5"/><circle cx="{ex}" cy="182" r="10" fill="{G}"/><circle cx="{ex+3}" cy="179" r="3" fill="#fff" opacity="0.8"/>')
    elif kind=='market':    # eyes with an up-tick
        for ex in (218,262):
            P(f'<circle cx="{ex}" cy="186" r="18" fill="{G}" opacity="0.7"/><path d="M{ex-9} 192 L{ex-2} 184 L{ex+2} 188 L{ex+10} 178" stroke="{hi}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind=='echo':      # happy listening eyes
        for ex in (218,262):
            P(f'<circle cx="{ex}" cy="186" r="18" fill="{G}" opacity="0.65"/><path d="M{ex-10} 191 Q{ex} 176 {ex+10} 191" stroke="{hi}" stroke-width="5.5" fill="none" stroke-linecap="round"/>')
    elif kind=='quantum':   # orbiting eyes
        for ex in (218,262):
            P(f'<circle cx="{ex}" cy="184" r="19" fill="{G}" opacity="0.7"/><ellipse cx="{ex}" cy="184" rx="15" ry="6" transform="rotate(-25 {ex} 184)" fill="none" stroke="{hi}" stroke-width="3"/><circle cx="{ex}" cy="184" r="5" fill="#fff"/>')
    P(f'<rect x="226" y="224" width="28" height="6" rx="3" fill="{ink}"/>')
    # hood
    P('<path d="M156 140 Q154 76 240 72 Q326 76 324 140 L316 190 L306 138 Q240 124 174 138 L164 190 Z" fill="#2F3D2A"/>')
    strands(P,(148,70,332,190),lambda x,y: (((x-240)/90)**2+((y-118)/44)**2<1 and y<136) or (118<y<176 and (164<x<178 or 302<x<316)),620,lmin=9,lmax=22,sway=sway/2)
    # head gear
    if kind=='watch':
        P(f'<line x1="240" y1="84" x2="240" y2="50" stroke="#8E9888" stroke-width="7" stroke-linecap="round"/>')
        P(f'<path d="M204 56 Q236 14 280 42 Q246 64 204 56 Z" fill="{M}" stroke="{ink}" stroke-width="3"/>')  # dish turned to the right
        P(f'<circle cx="262" cy="34" r="12" fill="{G}"/><circle cx="262" cy="34" r="4.5" fill="{hi}"/>')
    elif kind=='code':
        for x2 in (190,290):
            P(f'<line x1="{240+(x2-240)*0.4:.0f}" y1="84" x2="{x2}" y2="40" stroke="#8E9888" stroke-width="5" stroke-linecap="round"/>')
            P(f'<circle cx="{x2}" cy="40" r="13" fill="{G}"/><circle cx="{x2}" cy="40" r="5" fill="{hi}"/>')
    elif kind=='scout':
        for x,y,a,L in ((190,98,-130,44),(286,92,-70,50),(240,84,-100,38)):
            r=math.radians(a); x2=x+L*math.cos(r); y2=y+L*math.sin(r)
            P(f'<line x1="{x}" y1="{y}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#6B5A3A" stroke-width="5" stroke-linecap="round"/>')
            P(f'<ellipse cx="{x2:.0f}" cy="{y2:.0f}" rx="11" ry="5" transform="rotate({a+90} {x2:.0f} {y2:.0f})" fill="#728A4E"/>')
    elif kind=='command':   # officer's peaked cap with a gold star
        P(f'<path d="M168 96 Q166 44 240 38 Q314 44 312 96 Z" fill="#2F3D2A" stroke="{ink}" stroke-width="4"/>')
        P(f'<rect x="166" y="88" width="148" height="16" rx="5" fill="#1E281C" stroke="{ink}" stroke-width="3"/>')
        P(f'<path d="M180 102 Q240 124 300 102 L300 108 Q240 132 180 108 Z" fill="#121A15"/>')
        P(f'<line x1="172" y1="96" x2="308" y2="96" stroke="{acc}" stroke-width="3"/>')
        P(f'<g transform="translate(240 66) scale(1.3)"><path d="M0 -15 L4.4 -4.5 L15.7 -4.5 L6.6 2.5 L10 13.6 L0 6.8 L-10 13.6 L-6.6 2.5 L-15.7 -4.5 L-4.4 -4.5 Z" fill="{acc}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/></g>')
    elif kind=='ledger':    # accountant's eyeshade
        P(f'<path d="M168 96 L312 96 L300 70 L180 70 Z" fill="{acc}" fill-opacity="0.75" stroke="{ink}" stroke-width="3"/>')
        P(f'<rect x="176" y="92" width="128" height="8" rx="3" fill="#1E281C"/>')
    elif kind=='vault':     # keyhole crest
        P(f'<rect x="216" y="34" width="48" height="54" rx="10" fill="{M}" stroke="{ink}" stroke-width="3"/>')
        P(f'<circle cx="240" cy="54" r="8" fill="#0B0F0C"/><path d="M235 58 L245 58 L248 76 L232 76 Z" fill="#0B0F0C"/>')
    elif kind=='harbor':    # lighthouse lamp with its beam
        P(f'<path d="M262 46 L478 0 L478 120 Z" fill="{G}" opacity="0.45"/>')
        P(f'<rect x="224" y="58" width="32" height="30" fill="#C96A5A" stroke="{ink}" stroke-width="3"/><rect x="224" y="66" width="32" height="7" fill="#F2F2EA"/>')
        P(f'<rect x="218" y="34" width="44" height="26" rx="5" fill="{G}" stroke="{ink}" stroke-width="3"/><circle cx="240" cy="47" r="7" fill="#fff"/>')
        P(f'<path d="M214 34 L240 18 L266 34 Z" fill="#C96A5A" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>')
    elif kind=='forge':     # hard hat with headlamp
        P(f'<path d="M168 96 Q170 44 240 42 Q310 44 312 96 Z" fill="#E0A63A" stroke="{ink}" stroke-width="4"/>')
        P(f'<rect x="156" y="90" width="168" height="14" rx="6" fill="#C98E2C" stroke="{ink}" stroke-width="3"/>')
        P(f'<path d="M238 44 L242 44 L246 92 L234 92 Z" fill="#C98E2C"/>')
        P(f'<circle cx="240" cy="72" r="11" fill="{G}" stroke="{ink}" stroke-width="3"/><circle cx="240" cy="72" r="5" fill="#fff"/>')
    elif kind=='market':    # antenna with a chart flag
        P(f'<line x1="270" y1="86" x2="270" y2="22" stroke="#8E9888" stroke-width="6" stroke-linecap="round"/>')
        P(f'<rect x="272" y="22" width="56" height="36" rx="4" fill="#0B0F0C" stroke="{acc}" stroke-width="3"/><path d="M278 50 L290 40 L298 45 L320 28" stroke="{acc}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind=='echo':      # headphones with a mic
        P(f'<path d="M160 150 Q160 46 240 44 Q320 46 320 150" stroke="#2A3326" stroke-width="12" fill="none"/>')
        for ex in (156,324):
            P(f'<rect x="{ex-18}" y="132" width="36" height="58" rx="12" fill="{M}" stroke="{ink}" stroke-width="4"/><circle cx="{ex}" cy="161" r="9" fill="{G}"/>')
        P(f'<path d="M324 186 Q330 230 280 226" stroke="#2A3326" stroke-width="5" fill="none"/><circle cx="278" cy="226" r="7" fill="{acc}" stroke="{ink}" stroke-width="2"/>')
    elif kind=='quantum':   # orbit halo
        P(f'<ellipse cx="240" cy="62" rx="74" ry="18" fill="none" stroke="{acc}" stroke-width="5"/><circle cx="308" cy="68" r="8" fill="{G}"/><circle cx="308" cy="68" r="3.5" fill="#fff"/>')
    # front arm (right side of picture) with its item
    up=-(tilt+aR1+aR2)   # rotation that turns a held item upright again
    def item_R(x,y):
        hand(x,y)
        if kind=='command':   # open hand, glowing palm: "move out"
            P(f'<circle cx="{x}" cy="{y+14}" r="14" fill="{G}" opacity="0.85"/>')
        if kind=='ledger':    # a big CAMO coin held up
            P(f'<g transform="rotate({up} {x} {y+58})"><circle cx="{x}" cy="{y+58}" r="30" fill="{acc}" stroke="{ink}" stroke-width="4"/><circle cx="{x}" cy="{y+58}" r="22" fill="none" stroke="{hi}" stroke-width="3"/>')
            P(f'<text x="{x}" y="{y+70}" text-anchor="middle" font-family="sans-serif" font-weight="900" font-size="32" fill="#121A15">C</text></g>')
        if kind=='vault':     # shield, held upright
            c=y+64
            P(f'<g transform="rotate({up} {x} {c})">')
            P(f'<path d="M{x-46} {c-54} L{x+46} {c-54} L{x+42} {c+6} Q{x+30} {c+42} {x} {c+56} Q{x-30} {c+42} {x-42} {c+6} Z" fill="{M}" stroke="{ink}" stroke-width="5"/>')
            P(f'<path d="M{x-30} {c-40} L{x+30} {c-40} L{x+27} {c+4} Q{x+18} {c+28} {x} {c+38} Q{x-18} {c+28} {x-27} {c+4} Z" fill="#121A15" stroke="{acc}" stroke-width="4"/>')
            P(f'<g transform="translate({x} {c-6})"><rect x="-13" y="-3" width="26" height="22" rx="4" fill="none" stroke="{acc}" stroke-width="4"/><path d="M-7 -3 L-7 -10 Q0 -20 7 -10 L7 -3" fill="none" stroke="{acc}" stroke-width="4"/></g></g>')
        if kind=='harbor':    # lantern
            P(f'<line x1="{x}" y1="{y+28}" x2="{x}" y2="{y+44}" stroke="#2A3326" stroke-width="5"/>')
            P(f'<circle cx="{x}" cy="{y+72}" r="40" fill="{G}" opacity="0.7"/><rect x="{x-17}" y="{y+44}" width="34" height="50" rx="6" fill="#0B0F0C" fill-opacity="0.4" stroke="{ink}" stroke-width="4"/><circle cx="{x}" cy="{y+69}" r="9" fill="#fff"/>')
        if kind=='forge':     # pickaxe-hammer
            P(f'<rect x="{x-6}" y="{y+16}" width="12" height="92" rx="4" fill="#6B5A3A" stroke="{ink}" stroke-width="3"/>')
            P(f'<path d="M{x-46} {y+104} Q{x} {y+86} {x+46} {y+104} L{x+40} {y+116} Q{x} {y+102} {x-40} {y+116} Z" fill="{M}" stroke="{ink}" stroke-width="4"/>')
        if kind=='market':    # tablet with a rising chart, held upright
            P(f'<g transform="rotate({up} {x} {y+56})"><rect x="{x-38}" y="{y+27}" width="76" height="58" rx="7" fill="#0B0F0C" stroke="{acc}" stroke-width="4"/><path d="M{x-28} {y+73} L{x-12} {y+57} L{x+2} {y+65} L{x+28} {y+39}" stroke="{acc}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
        if kind=='echo':      # listening dish
            P(f'<line x1="{x}" y1="{y+28}" x2="{x}" y2="{y+48}" stroke="#2A3326" stroke-width="6"/><path d="M{x-34} {y+50} Q{x} {y+96} {x+34} {y+50} Z" fill="{M}" stroke="{ink}" stroke-width="4"/><circle cx="{x}" cy="{y+62}" r="6" fill="{acc}"/>')
        if kind=='quantum':   # glowing qubit
            P(f'<circle cx="{x}" cy="{y+62}" r="44" fill="{G}" opacity="0.8"/><circle cx="{x}" cy="{y+62}" r="20" fill="{hi}" stroke="{acc}" stroke-width="3"/>')
            P(f'<ellipse cx="{x}" cy="{y+62}" rx="34" ry="11" fill="none" stroke="#fff" stroke-width="2.5" transform="rotate(30 {x} {y+62})"/>')
    if kind=='scout':   # spyglass held to the right eye, pointing ahead
        P(f'<rect x="262" y="168" width="58" height="30" rx="6" fill="#2A3326" stroke="{ink}" stroke-width="4"/>')
        P(f'<rect x="316" y="164" width="96" height="38" rx="7" fill="{M}" stroke="{ink}" stroke-width="4"/>')
        P(f'<rect x="408" y="158" width="26" height="50" rx="7" fill="{M}" stroke="{ink}" stroke-width="4"/>')
        P(f'<ellipse cx="434" cy="183" rx="6" ry="20" fill="{hi}" stroke="{acc}" stroke-width="3"/>')
    limb(P,310,268,aR1,aR2,50,46,30,B,J,item_R)
    if kind=='code':   # holo screen in front of the hands
        P(f'<g transform="rotate(-6 390 300)"><rect x="330" y="236" width="128" height="92" rx="10" fill="#0B0F0C" fill-opacity="0.85" stroke="{acc}" stroke-width="4"/>')
        for i,w in enumerate((80,56,92,40,68)):
            P(f'<rect x="344" y="{252+i*14}" width="{w}" height="6" rx="3" fill="{acc}" opacity="{0.95-0.12*i:.2f}"/>')
        P('</g>')
    P('</g></svg>')
    return '\n'.join(o)

def peek(kind):
    """Head-and-shoulders crop for the website's peeking Seals: the top 250 px, with both hands gripping the bottom
    edge (the edge of the text box the Seal hides behind)."""
    full=seal(kind)
    full=full.replace('viewBox="0 0 480 600" width="480" height="600"','viewBox="0 0 480 250" width="480" height="250"',1)
    full=full.replace(f'<title>{SEALS[kind][3]}: a blocky CAMO watch-team robot in a ghillie suit, in action</title>',
                      f'<title>{SEALS[kind][3]} peeking</title>',1)
    M=f'url(#m-{kind})'
    hands=''.join(f'<rect x="{x}" y="214" width="46" height="40" rx="12" fill="{M}" stroke="{ink}" stroke-width="5"/>'
                  f'<line x1="{x+12}" y1="216" x2="{x+12}" y2="236" stroke="{ink}" stroke-width="3" opacity="0.5"/>'
                  f'<line x1="{x+24}" y1="216" x2="{x+24}" y2="236" stroke="{ink}" stroke-width="3" opacity="0.5"/>'
                  f'<line x1="{x+36}" y1="216" x2="{x+36}" y2="236" stroke="{ink}" stroke-width="3" opacity="0.5"/>' for x in (150,284))
    return full[:-len('</svg>')]+hands+'</svg>'

if __name__ == '__main__':
    for k in SEALS:
        open(f'seal-{k}.svg','w').write(seal(k))
        open(f'seal-{k}-peek.svg','w').write(peek(k))
