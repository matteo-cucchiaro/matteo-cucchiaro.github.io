"""Illustrazioni SVG del sito, disegnate a partire dai progetti. Decorative: il contenuto sta nel testo."""
BLUE, DEEP, MID, ICE, SKY, AQUA, WHITE = '#14427d', '#0b2750', '#1f62a8', '#e3f0fc', '#6fbdf5', '#b5d8f7', '#fff'
# Accenti: ognuno con il tono più scuro usato per le ombre.
CORAL, CORAL_D, SUN, SUN_D, LILAC, LILAC_D = '#ff8a68', '#d9623f', '#ffc94d', '#dc9f1c', '#c9c2ff', '#a196ea'


def svg(box, body, css=''):
    return f'<svg class="art {css}" viewBox="{box}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">{body}</svg>'


def rect(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def text(x, y, value, size=20, fill=DEEP, weight=600, anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{value}</text>'


def ticket(x, y, code, label, status, fill=ICE, turn=0, shadow=DEEP, tag=SKY):
    shape = 'M14 0H286a14 14 0 0 1 14 14V52a18 18 0 0 0 0 36v38a14 14 0 0 1-14 14H14a14 14 0 0 1-14-14V88a18 18 0 0 0 0-36V14A14 14 0 0 1 14 0Z'
    width = 26 + len(status) * 9
    return (f'<g transform="translate({x} {y}) rotate({turn})"><path d="{shape}" transform="translate(10 12)" fill="{shadow}"/><path d="{shape}" fill="{fill}"/>'
            f'<path d="M214 14V126" stroke="{BLUE}" stroke-width="2" stroke-dasharray="5 7"/>' + text(34, 52, code, 30, DEEP, 700) + text(34, 78, label, 17)
            + rect(34, 94, width, 28, tag, 14) + text(34 + width / 2, 113, status, 15, DEEP, 600, 'middle')
            + ''.join(rect(232 + i * 9, 40, 3 + i % 2 * 3, 60, BLUE) for i in range(5)) + '</g>')


def cylinder(x, y, w, h):
    r = w * .16
    body = f'M{x} {y}V{y + h}A{w / 2} {r} 0 0 0 {x + w} {y + h}V{y}Z'
    shade = f'M{x + w * .68} {y}V{y + h + r * .92}A{w / 2} {r} 0 0 0 {x + w} {y + h}V{y}Z'
    rings = ''.join(f'<path d="M{x} {y + h * k}A{w / 2} {r} 0 0 0 {x + w} {y + h * k}" fill="none" stroke="{BLUE}" stroke-width="5"/>' for k in (.33, .67))
    return (f'<path d="{body}" transform="translate(16 18)" fill="{DEEP}"/><path d="{body}" fill="{AQUA}"/><path d="{shade}" fill="#85b9e0"/>{rings}'
            f'<ellipse cx="{x + w / 2}" cy="{y}" rx="{w / 2}" ry="{r}" fill="{WHITE}"/><ellipse cx="{x + w / 2}" cy="{y}" rx="{w * .36}" ry="{r * .6}" fill="{AQUA}"/>')


def columns(x, base, width, height, values, fill=BLUE, peak=SKY):
    step = width / len(values)
    return ''.join(rect(round(x + i * step, 1), round(base - v / max(values) * height, 1), round(step * .66, 1), round(v / max(values) * height, 1), peak if v == max(values) else fill, 3) for i, v in enumerate(values))


def bubble(x, y, w, h, lines, shadow=DEEP):
    shape = f'M18 0H{w - 18}a18 18 0 0 1 18 18V{h - 18}a18 18 0 0 1-18 18H74L36 {h + 32}V{h}H18A18 18 0 0 1 0 {h - 18}V18A18 18 0 0 1 18 0Z'
    return (f'<g transform="translate({x} {y})"><path d="{shape}" transform="translate(10 12)" fill="{shadow}"/><path d="{shape}" fill="{ICE}"/>'
            + ''.join(text(26, 48 + i * 32, line, 25, DEEP, 650) for i, line in enumerate(lines)) + '</g>')


def hero(lang, values):
    it = lang == 'it'
    pipe = f'fill="none" stroke="{SKY}" stroke-width="14" stroke-linecap="round"'
    pulse = f'class="pulse" fill="none" stroke="{WHITE}" stroke-width="6" stroke-linecap="round" pathLength="100"'
    first, second = 'M300 120H400Q480 120 480 200V250', 'M480 492V530Q480 560 450 560H362'
    return svg('0 0 660 620', (
        rect(330, -20, 360, 330, MID) + rect(-20, 310, 350, 330, CORAL)
        + f'<path d="M660 0V230A230 230 0 0 1 430 0Z" fill="{SUN}"/><path d="M500 620A80 80 0 0 1 660 620Z" fill="{LILAC}"/>'
        + f'<path d="{first}" {pipe}/><path d="{first}" {pulse}/>' + cylinder(365, 262, 230, 190)
        + f'<path d="{second}" {pipe}/><path d="{second}" {pulse}/><path d="M364 534L336 560L364 586Z" fill="{SKY}"/>'
        + bubble(44, 62, 264, 112, ('Quali macchine', 'devo controllare?') if it else ('Which machines', 'need checking?'))
        + rect(42, 362, 290, 232, CORAL_D, 10) + rect(30, 350, 290, 232, WHITE, 10) + text(54, 390, 'P-01, P-03', 28, DEEP, 700) + rect(54, 412, 236, 10, '#85b9e0', 5) + rect(54, 434, 200, 10, '#85b9e0', 5)
        + rect(54, 456, 118, 10, SUN, 5) + columns(54, 562, 150, 74, values, BLUE, CORAL) + rect(220, 520, 78, 34, SUN, 17) + text(259, 543, 'MAN-01', 15, DEEP, 700, 'middle')), 'hero-art')


def tickets(lang, _):
    it = lang == 'it'
    a = ('Accessi', 'Nuovo', 'Gestionale', 'Assegnato', 'Report', 'Chiuso') if it else ('Access', 'New', 'ERP', 'Assigned', 'Reports', 'Closed')
    return svg('0 0 640 340', rect(0, 0, 640, 340, SUN) + ticket(-70, 24, 'T-0143', a[0], a[1], WHITE, -7, SUN_D) + ticket(424, 186, 'T-0137', a[4], a[5], AQUA, -7, SUN_D, WHITE) + ticket(132, 116, 'T-0142', a[2], a[3], WHITE, -7, SUN_D, CORAL))


def agent(lang, _):
    it = lang == 'it'
    q, n, s = ('Ordini per area a gennaio?', 'Nord', 'Sud') if it else ('Orders by region in January?', 'North', 'South')
    v = ('1.200 €', '800 €') if it else ('€1,200', '€800')
    return svg('0 0 640 340', rect(0, 0, 640, 340, BLUE) + rect(400, 0, 240, 340, MID)
        + f'<path d="M66 40H392a18 18 0 0 1 18 18V96a18 18 0 0 1-18 18H112L78 142V114H66A18 18 0 0 1 48 96V58A18 18 0 0 1 66 40Z" fill="{ICE}"/>' + text(74, 86, q, 23)
        + rect(174, 172, 430, 140, DEEP, 10) + rect(162, 160, 430, 140, WHITE, 10)
        + text(188, 212, n, 22) + rect(262, 192, 192, 28, SUN, 4) + text(568, 213, v[0], 22, DEEP, 700, 'end')
        + rect(188, 230, 380, 2, AQUA) + text(188, 268, s, 22) + rect(262, 248, 128, 28, BLUE, 4) + text(568, 269, v[1], 22, DEEP, 700, 'end'))


def documents(lang, _):
    def page(x, y, turn, fill, marked=False):
        lines = ''.join(rect(24, 62 + i * 24, (150, 132, 144, 96, 150, 120, 138)[i], 9, SUN if marked and i in (2, 3) else '#a9c4e4', 4) for i in range(7))
        return f'<g transform="translate({x} {y}) rotate({turn})">' + rect(9, 11, 200, 270, LILAC_D, 8) + rect(0, 0, 200, 270, fill, 8) + rect(24, 26, 88, 16, BLUE, 4) + lines + '</g>'
    a = ('Entro 4 ore lavorative', 'Fonte: DOC-01') if lang == 'it' else ('Within 4 working hours', 'Source: DOC-01')
    return svg('0 0 640 340', rect(0, 0, 640, 340, LILAC) + page(20, 70, -9, ICE) + page(116, 46, -2, WHITE, True)
        + f'<path d="M268 128H330Q356 128 356 150V168" fill="none" stroke="{BLUE}" stroke-width="6" stroke-linecap="round"/>'
        + rect(338, 180, 282, 112, LILAC_D, 14) + rect(328, 168, 282, 112, BLUE, 14) + text(352, 216, a[0], 22, WHITE) + text(352, 250, a[1], 18, ICE))


def chess(lang, _):
    squares = ''.join(rect(c * 90 - 40, r * 90 - 10, 90, 90, BLUE if (r + c) % 2 else ICE) for r in range(4) for c in range(8))

    def pawn(x, y, fill, shade):
        body = 'M0 0H88V-16H76Q58-46 57-78H66V-92H56A29 29 0 1 0 32-92H22V-78H31Q30-46 12-16H0Z'
        return (f'<g transform="translate({x} {y})"><path d="M8 0H88L150 26H70Z" fill="{DEEP}" opacity=".35"/><path d="{body}" fill="{fill}" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="M50-14H74Q56-46 55-76H48Q48-44 50-14Z" fill="{shade}"/></g>')

    def rook(x, y):
        body = 'M0 0H120V-22H104L94-128H108V-184H84V-164H72V-184H48V-164H36V-184H12V-128H26L16-22H0Z'
        return (f'<g transform="translate({x} {y})"><path d="M10 0H120L200 34H92Z" fill="{DEEP}" opacity=".35"/><path d="{body}" fill="{CORAL}" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="M72-24H102L92-126H72Z" fill="{CORAL_D}"/></g>')
    return svg('0 0 640 340', squares + pawn(66, 226, WHITE, AQUA) + rook(256, 282) + pawn(470, 214, WHITE, AQUA))


def flights(lang, values):
    label = 'Febbraio: 4,78% cancellati' if lang == 'it' else 'February: 4.78% cancelled'
    plane = 'M0-5L34-5L18-34H28L54-5H78Q92-5 92 2T78 9H54L28 38H18L34 9H12L2 20H-6L0 2L-6-16H2Z'
    return svg('0 0 640 340', rect(0, 0, 640, 340, ICE) + rect(0, 296, 640, 44, BLUE) + columns(48, 296, 560, 176, values, MID, CORAL)
        + text(48, 58, label, 24, DEEP, 700) + f'<path d="M205 236Q360 60 520 92" fill="none" stroke="{DEEP}" stroke-width="3" stroke-dasharray="4 10" stroke-linecap="round"/><g transform="translate(520 92) rotate(8)"><path d="{plane}" fill="{DEEP}"/></g>')


def hybrid(lang, _):
    it = lang == 'it'
    points = [(58, 70), (104, 44), (150, 82), (84, 122), (196, 50), (222, 104), (160, 138), (48, 176), (118, 190), (206, 178), (246, 150)]
    near = [(150, 82), (222, 104), (160, 138)]
    rows = [('P-01', '15/09'), ('P-02', '10/02'), ('P-03', '20/11')] if it else [('P-01', '15 Sep'), ('P-02', '10 Feb'), ('P-03', '20 Nov')]
    grid = ''.join(rect(392, 58 + i * 42, 212, 42, ICE if i != 1 else WHITE) + text(410, 86 + i * 42, a, 21, DEEP, 700) + text(588, 86 + i * 42, b, 19, DEEP, 500, 'end') for i, (a, b) in enumerate(rows))
    return svg('0 0 640 340', rect(0, 0, 640, 340, BLUE) + rect(320, 0, 320, 340, SUN)
               + ''.join(f'<path d="M180 108L{x} {y}" stroke="{SUN}" stroke-width="4"/>' for x, y in near)
               + ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="{SUN if (x, y) in near else SKY}"/>' for x, y in points) + f'<circle cx="180" cy="108" r="14" fill="{WHITE}"/>'
               + rect(402, 38, 212, 158, SUN_D, 8) + rect(392, 26, 212, 158, WHITE, 8) + rect(392, 26, 212, 32, AQUA, 8) + grid
               + f'<path d="M160 214V236Q160 258 182 258H206" fill="none" stroke="{SUN}" stroke-width="8" stroke-linecap="round"/><path d="M498 196V236Q498 258 476 258H434" fill="none" stroke="{BLUE}" stroke-width="8" stroke-linecap="round"/>'
               + rect(218, 226, 212, 88, DEEP, 14) + rect(210, 216, 220, 88, WHITE, 14) + text(320, 254, 'Dati + testi' if it else 'Data + text', 25, DEEP, 700, 'middle') + text(320, 284, 'con fonti' if it else 'with sources', 18, BLUE, 600, 'middle'))


def connector(lang, _):
    it = lang == 'it'
    names = ('Calendario', 'Archivio', 'Richieste') if it else ('Calendar', 'Archive', 'Requests')

    def window(y, name, fill):
        return (rect(440, y + 8, 176, 84, CORAL_D, 10) + rect(432, y, 176, 84, WHITE, 10) + rect(432, y, 176, 24, fill, 10) + rect(432, y + 14, 176, 10, fill)
                + ''.join(f'<circle cx="{448 + i * 14}" cy="{y + 12}" r="4" fill="{WHITE}"/>' for i in range(3)) + text(450, y + 61, name, 22, DEEP, 700))
    links = ''.join(f'<path d="M320 170H376Q396 170 396 {170 + d / 2}T416 {170 + d}H436" fill="none" stroke="{DEEP}" stroke-width="7"/>' for d in (-104, 0, 104))
    return svg('0 0 640 340', rect(0, 0, 640, 340, CORAL) + f'<path d="M160 170H260" stroke="{DEEP}" stroke-width="7"/>' + links
               + bubble(28, 112, 162, 92, ('Trova una', 'sala libera') if it else ('Find a', 'free room'), CORAL_D)
               + rect(244, 118, 124, 124, CORAL_D, 22) + rect(234, 106, 124, 124, BLUE, 22) + text(296, 180, 'MCP', 36, ICE, 700, 'middle')
               + window(24, names[0], BLUE) + window(128, names[1], MID) + window(232, names[2], BLUE))


def closing():
    """Composizione di forme per la chiusura, con gli stessi colori dell'apertura."""
    return svg('0 0 480 320', rect(0, 0, 160, 160, MID) + f'<path d="M0 160A160 160 0 0 1 160 0V160Z" fill="{SKY}"/>'
               + rect(160, 0, 160, 160, SUN) + f'<circle cx="240" cy="80" r="46" fill="{BLUE}"/>'
               + rect(320, 0, 160, 160, MID) + f'<path d="M320 0H480A160 160 0 0 1 320 160Z" fill="{CORAL}"/>'
               + rect(0, 160, 160, 160, CORAL) + ''.join(rect(28 + i * 28, 292 - h, 18, h, DEEP, 4) for i, h in enumerate((44, 70, 58, 100)))
               + rect(160, 160, 160, 160, DEEP) + f'<path d="M160 240A80 80 0 0 1 320 240Z" fill="{LILAC}"/><path d="M160 320A80 80 0 0 1 320 320Z" fill="{SKY}"/>'
               + rect(320, 160, 160, 160, ICE) + f'<path d="M320 320V160A160 160 0 0 1 480 320Z" fill="{SUN}"/>', 'closing')


CARDS = [hybrid, connector, agent, documents, tickets, chess, flights]
