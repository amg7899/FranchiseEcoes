#!/usr/bin/env python3
"""The ECOES Franchise brochure (A4), a short ad for e-mail and print (client, 2026-11-16: "a 2-page PDF with
the best slogans and the strongest points of both variants; the full-site PDF freezes the system"); four pages since
2026-12-03: page 3 "Financing" (FIN below: the ~10% start, the self-funding example and the "Important" note on the
charging price, condensed from the Financing page at the client's request), page 4 "For investors" (since 2026-11-23,
our short version of the client's comparison: INV below; client: "start with За инвеститори, readable, shortened to
the strongest arguments, not word for word").
Pages 1-2 take every sentence from the site's own pages (EN + BG), so the brochure says exactly what the site says, except
the opening lines at the top of page 1 (AUDIENCE: the client's text for the PDF, 2026-11-16; English ours); pages 3-4 are
our short versions of the Financing and Investors pages, with their figures unchanged.

  python3 tools/brochure/build.py              -> tools/brochure/bg.html, en.html (+ img/, generated)
  node tools/brochure/render.js <lang> <out.pdf> [png-dir]     (site served on :8765, e.g. scratch serve.sh)

Light on purpose: JPEG pictures sized for A4 at about 150 dpi, a vector QR code, the site's two fonts (subset by Chromium);
no blur, no transparency, so the PDF stays well under 1 MB and opens at once.
"""
import os, re, html
from bs4 import BeautifulSoup
from PIL import Image
import segno

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.join(ROOT, 'tools', 'brochure')
A = '../../'
SITE = 'https://franchise.ecoes.eu/'

def load(rel):
    return BeautifulSoup(open(os.path.join(ROOT, rel), encoding='utf-8').read(), 'html.parser')
NB_UNIT = re.compile(r'(\d) (?=(?:kW|kWh|kVA|V|EUR|USD|°C|г\.|км|km)(?!\w))')   # a number never breaks from its unit
def txt(el):
    if not el: return ''
    s = ' '.join(el.get_text(' ', strip=True).split()).replace(' ,', ',').replace(' !', '!').replace(' .', '.')
    return NB_UNIT.sub('\\1\u00a0', s)
WS = re.compile(r'[ \t\r\n\f\v]+')   # collapses source whitespace only (keeps the pages' no-break spaces)
NB_WORD = re.compile(r'(?<![\d.,])(\d+) (?=[^\W\d_])')   # page 3: a number never breaks from the word after it
def flat(el):
    """The text as written, without the spaces txt() puts at tag edges ('“<b>NO</b>”' stays '“NO”')."""
    if not el: return ''
    return NB_WORD.sub('\\1\u00a0', NB_UNIT.sub('\\1\u00a0', WS.sub(' ', el.get_text()).strip()))
def esc(s): return html.escape(s, quote=False)
def cell(s): return re.sub(r'(\(?\d+-[^\s)]+\)?)', r'<span class="nw">\1</span>', esc(s))   # '(7-day' stays whole
def nb(s):   # page 3: '≈ 1.200.000 EUR', '12 × 100.000', '5 минути' never break
    s = s.replace('≈ ', '≈\u00a0').replace(' × ', '\u00a0×\u00a0')
    return NB_WORD.sub('\\1\u00a0', NB_UNIT.sub('\\1\u00a0', s))
def cap(s): return re.sub(r'(\S+-\S+)', r'<span class="nw">\1</span>', esc(s))   # 'high-voltage' stays whole
SHORT = re.compile(r'(?<![\w-])(\w{1,2}) (?=\w)')   # page 3: 'в', 'и', 'по', 'a', 'of' … stay with the next word
def fx(s):   # page 3 (our own HTML): nb() + 'ноу-хау', '1-вата', '50% + 50%', 'ECOES JV' never break, a dash stays on its line
    s = SHORT.sub('\\1\u00a0', nb(s).replace('ECOES JV', 'ECOES\u00a0JV').replace(' – ', '\u00a0– '))
    s = re.sub(r'(\d+%) \+ (\d+%)', '<span class="nw">\\1 + \\2</span>', s)
    return re.sub(r'(\w+-\w+)', r'<span class="nw">\1</span>', s)

def images():
    os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
    out = {}
    hero = Image.open(os.path.join(ROOT, 'assets/img/home/hero-bluehour-1672.jpg')).convert('RGB')
    hero = hero.resize((1240, round(hero.height * 1240 / hero.width)), Image.LANCZOS)
    hero.save(os.path.join(HERE, 'img/hero.jpg'), quality=80, optimize=True, progressive=True); out['hero'] = 'img/hero.jpg'
    mc = Image.open(os.path.join(ROOT, 'assets/img/v2/cut-multicharger-1100.webp')).convert('RGBA')
    bg = Image.new('RGBA', mc.size, (255, 255, 255, 255)); bg.alpha_composite(mc)
    bg = bg.convert('RGB').resize((780, round(mc.height * 780 / mc.width)), Image.LANCZOS)
    bg.save(os.path.join(HERE, 'img/mobile.jpg'), quality=82, optimize=True); out['mobile'] = 'img/mobile.jpg'
    # the client's visualisation of the Box at a restaurant, gas station, hotel and supermarket (2026-11-16), on white
    box = Image.open(os.path.join(ROOT, 'assets/img/box/stationary2-1600.webp')).convert('RGB')
    box = box.resize((1100, round(box.height * 1100 / box.width)), Image.LANCZOS)
    box.save(os.path.join(HERE, 'img/box.jpg'), quality=88, optimize=True); out['box'] = 'img/box.jpg'
    # page 3, as in the client's document: the battery picture (its three parts, from the Investors page) and
    # the MultiCharger on its trailer twelve times (the cut-out set on white, as on the site: no transparency in the PDF)
    for key, name, w in (('bat_pylons', 'battery-pylons-400', 300), ('bat_trafo', 'battery-transformer-400', 300), ('bat_trucks', 'battery-trucks-760', 560)):
        im = Image.open(os.path.join(ROOT, f'assets/img/investors/{name}.webp')).convert('RGB')
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(HERE, f'img/{key}.jpg'), quality=86, optimize=True); out[key] = f'img/{key}.jpg'
    tr = Image.open(os.path.join(ROOT, 'assets/img/v2/cut-multicharger-640.webp')).convert('RGBA')
    tr = tr.resize((300, round(tr.height * 300 / tr.width)), Image.LANCZOS)
    bg = Image.new('RGBA', tr.size, (255, 255, 255, 255)); bg.alpha_composite(tr)
    bg.convert('RGB').save(os.path.join(HERE, 'img/trailer.jpg'), quality=88, optimize=True); out['trailer'] = 'img/trailer.jpg'
    return out

# The client's opening lines (2026-11-16, for the PDF only): typos and commas fixed, normal case like the rest of the
# site, and "за" not repeated in the items (the heading ends with it); English ours.
AUDIENCE = {
    'bg': ('Сертифициран продукт за:', [
        ('Фирми', ', които искат да увеличат клиентите и приходите си и да намалят разходите си.'),
        ('Предприемачи', ', които искат да влязат в енергийния бизнес и да изградят мрежа от зарядни станции.'),
        ('Лица', ', желаещи да имат собствен достъпен бизнес, генериращ печалби от първия ден.')]),
    'en': ('A certified product for:', [
        ('Companies', ' that want to increase their customers and revenue and reduce their costs.'),
        ('Entrepreneurs', ' who want to enter the energy business and build a network of charging stations.'),
        ('Individuals', ' who want an affordable business of their own that generates profit from the first day.')]),
}

# Page 2's headline figures (client, 2026-11-24, after a review in another chat: "25% instead of 50% in front, the
# figures as forecasts"): gross profit a month at 25 % load from the product tables; the payback doubles the client's
# "about 5 months" at 50 % (half the profit, twice the time).
P2 = {
    'bg': dict(mob='Прогнозна брутна печалба на месец на един ECOES MultiCharger Mobile при 25% натовареност.',
               box='Прогнозна брутна печалба на месец на един ECOES MultiCharger Box при 25% натовареност.',
               pay='Прогнозно изплащане: около 10 месеца'),
    'en': dict(mob='Forecast gross profit a month of one ECOES MultiCharger Mobile at 25% load.',
               box='Forecast gross profit a month of one ECOES MultiCharger Box at 25% load.',
               pay='Forecast payback: about 10 months'),
}

# Page 3 "For investors" (client, 2026-11-23: start with "За инвеститори"; "don't copy my document word for word, shorten it
# to the strongest arguments and make it readable"): our short version of the client's document "Battery Mobile Charging
# Station vs. ECOES MultiCharger Box" (its figures unchanged; the full text is on the Investors page). Rows of the table:
# (label, under the label, battery, battery note, Box, Box note).
INV = {
    'bg': dict(
        kicker='За инвеститори',
        title='Мобилна зарядна станция с батерии срещу ECOES MultiCharger Box',
        sub='Икономическата реалност в цифри',
        hook='„Предлагате ли мобилни зарядни станции с батерии?“ Отговорът ни е <b>„НЕ“</b>. Станциите само с батерии изглеждат '
             'добре на хартия, но в реални условия носят <b>загуби от първия ден</b>. ECOES MultiCharger Box носи <b>печалба от първия ден</b>.',
        cols=('Мобилна станция с батерии', 'ECOES MultiCharger Box'),
        rows=[('Начална инвестиция', '', '≈ 1.200.000 EUR', '', '≈ 100.000 EUR', '12 пъти по-малко'),
              ('Разходи за курсове', 'за година', '≈ 200.000 EUR', 'дизел за влекача, шофьори, гуми, застраховки', '0 EUR', 'без курсове и шофьори'),
              ('Всеки ден', '', '400 км с 30-тонни контейнери', '2 контейнера по 2.000 kWh до подстанцията в града и обратно', 'Работи на място', 'без контейнери по магистралата'),
              ('Електрическа мрежа', '', 'Нужна е мощна мрежа', 'присъединяване 1000 kVA за зареждането', '100% независим от мрежата', 'гориво за 5 минути, работи 24/7')],
        same='Една и съща сума – 1.200.000 EUR',
        bat=('1 мобилна станция с батерии', 'над 1.200.000 EUR'),
        box=('12 броя ECOES MultiCharger Box', '12 × 100.000 EUR'),
        profit='Прогнозна брутна печалба при 50% натовареност',
        bat_profit=('≈ 16.500 EUR', 'на месец', '≈ 200.000 EUR годишно'),
        box_profit=('≈ 311.040 EUR', 'на месец', '≈ 3.732.480 EUR годишно'),
        pay='С 12 броя ECOES MultiCharger Box прогнозното изплащане е около 5–6 месеца.',
        statement='При по-висока натовареност брутната печалба расте пропорционално!'),
    'en': dict(
        kicker='For investors',
        title='Battery mobile charging station vs. ECOES MultiCharger Box',
        sub='The economic reality in numbers',
        hook='“Do you offer battery-powered mobile charging stations?” Our answer is <b>“NO”</b>. Battery-only stations look good '
             'on paper, but in real conditions they <b>lose money from day one</b>. The ECOES MultiCharger Box <b>makes a profit from day one</b>.',
        cols=('Battery mobile station', 'ECOES MultiCharger Box'),
        rows=[('Initial investment', '', '≈ €1,200,000', '', '≈ €100,000', '12 times less'),
              ('Hauling costs', 'per year', '≈ €200,000', 'tractor diesel, drivers, tires, insurance', '€0', 'no trips, no drivers'),
              ('Every day', '', '400 km with 30-ton containers', '2 containers of 2,000 kWh to the city substation and back', 'Works on site', 'no containers on the highway'),
              ('Power grid', '', 'Needs a strong grid', 'a 1000 kVA connection for recharging', '100% off-grid', 'refuel in 5 minutes, runs 24/7')],
        same='The same amount – €1,200,000',
        bat=('1 battery mobile station', 'over €1,200,000'),
        box=('12 × ECOES MultiCharger Box', '12 × €100,000'),
        profit='Forecast gross profit at 50% utilization',
        bat_profit=('≈ €16,500', 'a month', '≈ €200,000 a year'),
        box_profit=('≈ €311,040', 'a month', '≈ €3,732,480 a year'),
        pay='With 12 ECOES MultiCharger Box units, the forecast payback is about 5–6 months.',
        statement='At a higher utilization rate, gross profit increases proportionally!'),
}

# Page 3 "Financing" (client, 2026-12-03: "the new things – that the client can start with only 10 thousand euros for the
# leases, and the one about the pricier power – put them in the brochure; shorter texts, but hooking and professional;
# don't spoil the layout; add a page if needed"): our short version of the Financing page (#page-title is the kicker),
# its figures unchanged, the full text stays on the page. The bar shows the base price of 100.000 EUR as the page
# splits it: the hardware half (20% of it down = 10% of the price, 40% leased) and the licence half (instalments).
FIN = {
    'bg': dict(
        title='Старт само с ~10% самоучастие',
        big='≈ 10.000', big_cap='самоучастие при базова цена 100.000 EUR',
        lead='Хибридна схема: лизинг за хардуера и директно разсрочено плащане за франчайз лиценза – подобно на покупка на автомобил на лизинг.',
        halves=('Хардуер – 50%', 'Франчайз лиценз, софтуер и ноу-хау – 50%'),
        segs=('лизинг', '12 или 24 вноски'),
        hw='<b>≈ 10.000 EUR самоучастие</b> (20% от хардуера), а останалите ≈ 40.000 EUR – на лизинг за 12 до 60 месеца. '
           'Одобрението и лихвените условия се определят от лизингодателя.',
        lic='<b>12 или 24 равни месечни вноски</b> директно към ECOES JV, без банково или лизингово одобрение.',
        ex='Изплащане от оборота още при 10% натовареност',
        eq=[('≈ 5.184', 'брутна печалба на месец'),
            ('≈ 3.000', 'месечни вноски: лизинг за 48 месеца, лиценз на 24 вноски'),
            ('≈ 2.000', 'положителен паричен поток всеки месец')],
        basis='≈ 2,4 часа зареждане на ден при 120 kW и брутен марж около 0,60 EUR/kWh. Примерът е ориентировъчен: реалният '
              'резултат зависи от локацията, натовареността, цената на горивото и цената на зареждането.',
        imp='Важно: цената на зареждането',
        imp_points=[('Без ценова конкуренция', 'Цената не се сравнява с домашните тарифи: мощно DC зареждане по магистрали, '
                     'в курорти и индустриални зони, където мрежата не стига.'),
                    ('Добавена стойност', 'Клиентите приемат по-високата тарифа като цената на горивото по магистралите – '
                     'срещу бързо и сигурно зареждане по пътя.'),
                    ('Пълна свобода в цените', 'Цените, на kWh или на сесия, определяте вие: по-високи на транзитни точки, '
                     'преференциални за клиентите на вашия хотел или обект.')],
        opts=[('Плащане 50% + 50%', '50% авансово, а останалите 50% – директно разсрочени за 12 до 24 месеца, без лизингово '
               'одобрение. Станцията носи приходи, докато се изплаща.'),
              ('Застраховане', 'Пълно съдействие чрез международни брокери: имуществени (кражба, вандализъм, бедствия, аварии) '
               'и финансови застраховки (лизинг, кредит).'),
              ('Обратно изкупуване', 'Договорна опция за 50% от покупната цена между 1-вата и 3-тата година, след като '
               'съоръжението и франчайз договорът са изцяло изплатени.')],
        calc='Вижте печалбата при натовареност 25%, 50% и 75% в калкулатора на печалбата.',
        qr='Калкулатор на печалбата'),
    'en': dict(
        title='Launch with only ~10% down payment',
        big='≈ 10,000', big_cap='down payment at a base price of 100,000 EUR',
        lead='A hybrid model: leasing for the hardware and deferred payment for the franchise licence – like leasing a '
             'standard company car.',
        halves=('Hardware – 50%', 'Franchise licence, software and know-how – 50%'),
        segs=('leasing', '12 or 24 instalments'),
        hw='<b>≈ 10,000 EUR down payment</b> (20% of the hardware), the remaining ≈ 40,000 EUR leased over 12 to 60 months. '
           'Approval and interest terms are set by the lessor.',
        lic='<b>12 or 24 equal monthly instalments</b> directly with ECOES JV, with no bank or leasing approval required.',
        ex='Self-funding from just 10% load',
        eq=[('≈ 5,184', 'gross profit a month'),
            ('≈ 3,000', 'monthly payments: a 48-month lease, the licence in 24 instalments'),
            ('≈ 2,000', 'positive cash flow every month')],
        basis='≈ 2.4 charging hours a day at 120 kW and a gross margin of about 0.60 EUR/kWh. This example is indicative: '
              'actual results depend on location, load, fuel prices and charging tariffs.',
        imp='Important: the price of charging',
        imp_points=[('No price competition', 'The price is not compared with home or city tariffs: high-power DC charging on '
                     'highways, at resorts and in industrial zones where the grid falls short.'),
                    ('Added value for drivers', 'Customers accept the higher tariff like the price of fuel on the highway – for '
                     'fast, reliable charging on the road.'),
                    ('Full pricing freedom', 'You set the prices, per kWh or per session: higher at busy transit points, '
                     'preferential for the customers of your hotel or business.')],
        opts=[('50% + 50% payment', '50% upfront and the other 50% deferred directly over 12 to 24 months, with no leasing '
               'approval. The station earns while it is being paid off.'),
              ('Insurance', 'Full assistance through international brokers: property (theft, vandalism, disasters, failures) '
               'and financial insurance (lease, credit).'),
              ('Guaranteed buy-back', 'A contractual option at 50% of the purchase price between the 1st and 3rd year, once the '
               'equipment and the franchise agreement are paid in full.')],
        calc='See the profit at 25%, 50% and 75% load in the profit calculator.',
        qr='Profit calculator'),
}

def texts(lang):
    p = 'bg/' if lang == 'bg' else ''
    home = load(p + 'index.html').find('main')
    t = {}
    t['kicker'] = txt(home.select_one('.hero h1 .hero-kind')) or txt(home.select_one('.hero h1'))
    t['slogan'] = txt(home.select_one('.hero .hero-statement'))
    intro = txt(home.select_one('.intro p'))
    t['intro'] = intro
    t['punch'] = txt(home.select_one('.intro .punchline'))
    cards = home.select('.offer-card')
    t['mobile'] = (txt(cards[1].select_one('h3')), txt(cards[1].select_one('p')))
    t['box'] = (txt(cards[2].select_one('h3')), txt(cards[2].select_one('p')))
    t['figs'] = [(txt(c.select_one('dd')), txt(c.select_one('dt'))) for c in home.select('.figures-band--home .chip')]
    why = home.select('.why .tiles > *')
    def pane(i):
        el = why[i]; h = el.select_one('h3'); ps = el.select('p')
        return (txt(h), ' '.join(txt(x) for x in ps))
    t['why'] = [pane(i) for i in range(len(why))]
    t['profit_title'] = txt(home.select_one('#profit .section-title, #profit h2'))
    rows = home.select('#profit table tbody tr') or load(p + 'multicharger/index.html').select('#gross-profit table tbody tr')
    t['mob_month'] = [round((float(r['data-dc']) + float(r['data-service'])) * 30) for r in rows]
    box = load(p + 'multicharger-box/index.html')
    t['box_month'] = [round((float(r['data-dc']) + float(r['data-service'])) * 30) for r in box.select('#gross-profit table tbody tr')]
    t['box_auto'] = txt(box.select('#what .prose b')[-1])
    fin = load(p + 'financing/index.html')
    t['fin_title'] = txt(fin.select_one('#page-title'))
    t['fin'] = [txt(h) for h in fin.select('.pillars h3')]
    t['fin_notice'] = txt(fin.select_one('.notice'))
    t['lead'] = txt(fin.select_one('.closing .lead')); t['statement'] = txt(fin.select_one('.closing .statement'))
    fr = txt(load(p + 'franchise/index.html').find('main'))
    m = re.search(r'(Всички плащания|All payments)[^.]*\.', fr); t['pay'] = m.group(0) if m else ''
    lis = [txt(li) for li in home.select('#pre-order li')]
    sales = next(x for x in lis if x.startswith(('Продажбите на', 'Sales of the')))
    sales = re.match(r'^(.*?(?:сертификация|certification process)\.)', sales).group(1)
    orders = next(x for x in lis if x.startswith(('Поръчките за доставка', 'Orders for delivery')))
    t['ann'] = [sales, orders]
    t['preorder'] = 'Предварителна заявка' if lang == 'bg' else 'Pre-order'
    foot = load(p + 'contact-us/index.html').select_one('footer')
    t['foot'] = txt(foot)
    # page 3: our short text (INV) and the labels of the document's battery picture, as on the Investors page
    inv = load(p + 'investors/index.html').find('main')
    t['inv_fig'] = {f['class'][0]: flat(f.figcaption) for f in inv.select('.bat-fig figure')}   # bat-grid, bat-trucks, bat-trafo
    t['inv_grid'] = inv.select_one('.box-grid')['aria-label']
    return t

def num(v, lang): return f'{v:,}'.replace(',', '.') if lang == 'bg' else f'{v:,}'

def page(lang, t, img):
    L = lang == 'bg'
    v = INV[lang]
    why = {h: d for h, d in t['why'] if h}
    pick_bg = ['Там, където няма зарядни станции', 'Готов сертифициран актив вместо години разработка', 'Мобилен, стационарен или смесен режим',
               'Около 20% допълнителни приходи', 'Резервно захранване и стационарна зарядна станция', 'Хардуер, софтуер и дистанционна поддръжка']
    pick_en = ['Where there are no charging stations', 'A ready certified asset instead of years of development', 'Mobile, stationary or mixed mode',
               'About 20% additional revenue', 'Backup power and a stationary charging station', 'Hardware, software and remote support']
    reasons = [(h, why[h]) for h in (pick_bg if L else pick_en)]
    q = P2[lang]
    mob_sentence = nb(q['mob'].format(v=num(t['mob_month'][1], lang)))
    box_sent = nb(q['box'].format(v=num(t['box_month'][1], lang)))
    loads = [10, 25, 50, 75, 100]
    def bars(vals):
        top = 60000
        return ('<div class="chart"><ol class="bars">' + ''.join(f'<li style="--f:{v / top:.4f}"><b>{num(v, lang)}</b></li>' for v in vals)
                + '</ol><ol class="axis">' + ''.join(f'<li>{l}%</li>' for l in loads) + '</ol></div>')
    qr = segno.make(SITE + ('bg/' if L else '') + '#pre-order', error='m')
    qr_svg = qr.svg_inline(dark='#062925', light='#ffffff', border=4, omitsize=True)
    f = FIN[lang]
    qc = segno.make(SITE + ('bg/' if L else '') + 'calculator/', error='m')
    qc_svg = qc.svg_inline(dark='#062925', light='#ffffff', border=4, omitsize=True)
    ops = ('−', '=')
    eq = ''.join((f'<span class="op">{ops[i - 1]}</span>' if i else '')
                 + f'<div class="{"c res" if i == 2 else "c"}"><p class="v">{fx(v)}<small> EUR</small></p><p class="l">{fx(esc(l))}</p></div>'
                 for i, (v, l) in enumerate(f['eq']))
    icon = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true"><circle cx="12" cy="12" r="9.25"/><path d="M12 7.5v5.5"/><path d="M12 16.6h0" stroke-width="2.6"/></svg>')
    phones_bg = [('Моб./WhatsApp', '+359 889988042'), ('Телефон и WhatsApp', '+44 7460659111')]
    phones_en = [('Mobile/WhatsApp', '+359 889988042'), ('Phone & WhatsApp', '+44 7460659111')]
    phones = phones_bg if L else phones_en
    cities = ('София', 'Лондон') if L else ('Sofia', 'London')
    unit = 'EUR на месец' if L else 'EUR a month'
    aud_h, aud_items = AUDIENCE[lang]
    aud = f'<div class="aud"><h2>{esc(aud_h)}</h2><ul>' + ''.join(f'<li><b>{esc(a)}</b>{esc(b)}</li>' for a, b in aud_items) + '</ul></div>'
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><title>ECOES Franchise</title>
<style>
@font-face {{ font-family: "Unbounded"; font-weight: 200 700; src: url("{A}assets/fonts/unbounded-cyrillic.woff2") format("woff2"); unicode-range: U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116; }}
@font-face {{ font-family: "Unbounded"; font-weight: 200 700; src: url("{A}assets/fonts/unbounded-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }}
@font-face {{ font-family: "Wix Madefor Text"; font-weight: 400 800; src: url("{A}assets/fonts/wix-madefor-text-cyrillic.woff2") format("woff2"); unicode-range: U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116; }}
@font-face {{ font-family: "Wix Madefor Text"; font-weight: 400 800; src: url("{A}assets/fonts/wix-madefor-text-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }}
@page {{ size: A4; margin: 0; }}
:root {{ --haze:#f2f6f3; --paper:#ffffff; --ink:#0b1d19; --text:#22302c; --mute:#3b4a45; --pine:#0d4a44; --deep:#062925; --mint:#a6f4d2; --leaf:#1fa36c; --line:#d5e2dc; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
:lang(bg), :lang(bg) * {{ font-feature-settings: "locl" 0; }}
body {{ font-family: "Wix Madefor Text", sans-serif; color: var(--text); background: var(--haze); font-size: 10pt; line-height: 1.45; font-weight: 450; }}
.page {{ width: 210mm; height: 297mm; padding: 9mm 12mm 7.5mm; position: relative; overflow: hidden; background: var(--haze); page-break-after: always; display: flex; flex-direction: column; }}
.page:last-child {{ page-break-after: auto; }}
.page > * {{ flex-shrink: 0; }}
.top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 4mm; }}
.top img {{ height: 12mm; }}
.aud {{ background: var(--paper); border: .3mm solid var(--line); border-radius: 4mm; padding: 4mm 5mm 4.4mm; margin-bottom: 5mm; }}
.aud h2 {{ font-family: "Unbounded"; font-weight: 500; font-size: 11pt; line-height: 1.2; color: var(--pine); margin-bottom: 2.6mm; }}
.aud ul {{ list-style: none; display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm; }}
.aud li {{ font-size: 9.6pt; line-height: 1.36; text-wrap: pretty; padding-left: 4mm; position: relative; color: var(--text); }}
.aud li::before {{ content: ""; position: absolute; left: 0; top: 1.45mm; width: 1.9mm; height: 1.9mm; border-radius: 50%; background: var(--leaf); }}
.aud li b {{ font-weight: 700; color: var(--ink); }}
.top .url {{ font-family: "Unbounded"; font-weight: 500; font-size: 9pt; color: var(--pine); }}
.kicker {{ font-family: "Unbounded"; font-weight: 500; font-size: 10pt; color: var(--pine); margin-bottom: 2.4mm; }}
h1 {{ font-family: "Unbounded"; font-weight: 500; font-size: 20pt; line-height: 1.16; color: var(--ink); letter-spacing: -.01em; max-width: 172mm; }}
.hero {{ margin: 5mm 0 4.5mm; flex: 1 0 46mm; min-height: 46mm; border-radius: 5mm; overflow: hidden; position: relative; }}
.hero img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 62%; display: block; }}
.intro {{ font-size: 10.6pt; line-height: 1.45; color: var(--text); max-width: 176mm; }}
.products {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 5mm; }}
.prod {{ background: var(--paper); border-radius: 4mm; padding: 5mm 5mm 5.5mm; border: .3mm solid var(--line); display: flex; flex-direction: column; }}
.prod .pic {{ height: 29mm; display: flex; align-items: center; justify-content: center; margin-bottom: 3.5mm; border-radius: 2.5mm; overflow: hidden; }}
.prod .pic img {{ max-width: 100%; max-height: 100%; display: block; }}
.prod .pic--photo img {{ width: 100%; height: 100%; object-fit: cover; }}
.prod h2 {{ font-family: "Unbounded"; font-weight: 500; font-size: 11.5pt; line-height: 1.2; color: var(--ink); margin-bottom: 2mm; }}
.prod p {{ font-size: 9.9pt; line-height: 1.4; }}
.prod p + p {{ margin-top: 2mm; }}
.prod .auto {{ font-weight: 700; color: var(--pine); }}
.figs {{ margin-top: 4.5mm; background: var(--deep); border-radius: 4mm; display: grid; grid-template-columns: repeat(4, 1fr); padding: 5mm 6mm; gap: 4mm; }}
.figs div {{ border-left: .3mm solid rgba(166,244,210,.35); padding-left: 3.5mm; }}
.figs dd {{ font-family: "Unbounded"; font-weight: 400; font-size: 14pt; color: #ffffff; line-height: 1.15; white-space: nowrap; }}
.figs dt {{ font-size: 9.2pt; line-height: 1.3; text-wrap: balance; font-weight: 500; color: #dceae4; margin-top: 1.2mm; }}
/* page 2 */
.profit {{ background: var(--deep); color: #dceae4; border-radius: 5mm; padding: 5.5mm 7mm 5mm; }}
.profit h2 {{ font-family: "Unbounded"; font-weight: 500; font-size: 13pt; line-height: 1.2; color: #ffffff; margin-bottom: 3.5mm; }}
.pcols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; }}
.pcol {{ display: flex; flex-direction: column; }}
.pcol .name {{ font-family: "Unbounded"; font-weight: 500; font-size: 9.5pt; color: var(--mint); margin-bottom: 2mm; }}
.pcol .big {{ font-family: "Unbounded"; font-weight: 300; font-size: 26pt; line-height: 1; color: #ffffff; letter-spacing: -.01em; }}
.pcol .big small {{ font-size: 12pt; font-weight: 400; color: #dceae4; margin-left: 1.5mm; letter-spacing: 0; }}
.pcol .cap {{ font-size: 9.2pt; line-height: 1.36; margin-top: 1.8mm; color: #dceae4; }}
.pcol .pay {{ font-weight: 700; font-size: 9.8pt; color: #ffffff; margin-top: 1.2mm; }}
.chart {{ margin-top: auto; padding-top: 3mm; }}
.bars, .axis {{ list-style: none; display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.5mm; }}
.bars {{ align-items: end; height: 12mm; border-bottom: .3mm solid rgba(166,244,210,.4); }}
.bars li {{ position: relative; height: calc(var(--f) * 8mm); background: var(--mint); border-radius: 1mm 1mm 0 0; }}
.bars b {{ position: absolute; left: -2mm; right: -2mm; bottom: 100%; margin-bottom: .7mm; text-align: center; font-weight: 600; font-size: 8pt; line-height: 1.2; color: #ffffff; white-space: nowrap; }}
.axis {{ margin-top: 1mm; text-align: center; font-size: 8pt; line-height: 1.3; font-weight: 500; color: #dceae4; }}
.paynote {{ margin-top: 3.5mm; font-size: 9pt; line-height: 1.38; text-wrap: pretty; color: #dceae4; border-top: .3mm solid rgba(166,244,210,.25); padding-top: 3mm; }}
.page--2 {{ justify-content: space-between; gap: 2.8mm; }}
.reasons {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm 7mm; }}
.reasons h3 {{ font-family: "Unbounded"; font-weight: 500; font-size: 9.6pt; line-height: 1.22; color: var(--ink); margin-bottom: 1.1mm; padding-left: 4.2mm; position: relative; }}
.reasons h3::before {{ content: ""; position: absolute; left: 0; top: 1.3mm; width: 2mm; height: 2mm; border-radius: 50%; background: var(--leaf); }}
.reasons p {{ font-size: 9pt; line-height: 1.36; text-wrap: pretty; padding-left: 4.2mm; color: var(--text); }}
.finance {{ background: var(--paper); border: .3mm solid var(--line); border-radius: 4mm; padding: 3.6mm 5mm; }}
.finance h2 {{ font-family: "Unbounded"; font-weight: 500; font-size: 10pt; color: var(--pine); margin-bottom: 2mm; }}
.finance ul {{ list-style: none; display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.6mm 8mm; }}
.finance li {{ font-size: 9.2pt; line-height: 1.32; padding-left: 4mm; position: relative; }}
.finance li::before {{ content: ""; position: absolute; left: 0; top: 1.4mm; width: 1.8mm; height: 1.8mm; border-radius: 50%; background: var(--leaf); }}
.closing .lead {{ font-size: 10.5pt; color: var(--text); margin-bottom: 1.2mm; }}
.closing .statement {{ font-family: "Unbounded"; font-weight: 500; font-size: 11pt; line-height: 1.3; color: var(--pine); }}
.cta {{ display: grid; grid-template-columns: 1fr auto; gap: 6mm; align-items: end; border-top: .3mm solid var(--line); padding-top: 3.5mm; }}
.cta .ann p {{ font-size: 9.3pt; line-height: 1.36; }}
.cta .ann p + p {{ margin-top: 1.4mm; font-weight: 700; color: var(--pine); }}
.cta .contacts {{ margin-top: 2.2mm; display: flex; flex-wrap: wrap; gap: 1mm 6mm; font-size: 9.3pt; }}
.cta .contacts span b {{ font-weight: 600; color: var(--ink); }}
.qr {{ text-align: center; }}
.qr svg {{ width: 20mm; height: 20mm; display: block; margin: 0 auto 1.5mm; }}
.qr p {{ font-family: "Unbounded"; font-weight: 500; font-size: 8.6pt; color: var(--pine); line-height: 1.3; }}
.page--inv {{ gap: 2.2mm; justify-content: space-between; }}
.page--inv .top {{ margin-bottom: 0; }}
.nw {{ white-space: nowrap; }}
.inv-kicker {{ font-family: "Unbounded"; font-weight: 500; font-size: 26pt; line-height: 1.1; color: var(--ink); letter-spacing: -.012em; }}
.inv-title {{ margin-top: 2.2mm; font-family: "Unbounded"; font-weight: 500; font-size: 12.5pt; line-height: 1.3; color: var(--pine); }}
.inv-title small {{ display: block; margin-top: .8mm; font-family: "Wix Madefor Text"; font-weight: 500; font-size: 10.8pt; color: var(--text); }}
.inv-hook {{ font-size: 11.3pt; line-height: 1.45; }}
.inv-hook b {{ font-weight: 700; color: var(--ink); }}
.inv-table {{ width: 100%; border-collapse: separate; border-spacing: 0; background: var(--paper); border: .3mm solid var(--line); border-radius: 4mm; overflow: hidden; table-layout: fixed; font-size: 10.6pt; line-height: 1.3; }}
.inv-table th, .inv-table td {{ text-align: left; vertical-align: top; padding: 1.9mm 3.2mm; border-bottom: .3mm solid var(--line); }}
.inv-table tbody tr:last-child > * {{ border-bottom: 0; }}
.inv-table thead th {{ font-size: 10.4pt; font-weight: 600; color: var(--ink); vertical-align: bottom; }}
.inv-table col.m {{ width: 25%; }}
.inv-table col.b {{ width: 37%; }}
.inv-table tbody th {{ font-weight: 600; color: var(--ink); }}
.inv-table small {{ display: block; margin-top: .4mm; font-size: 9.6pt; font-weight: 450; line-height: 1.3; color: var(--text); }}
.inv-table td b {{ display: block; font-weight: 700; color: var(--ink); }}
.inv-table .ours {{ background: #e3f3ea; }}
.inv-table .ours b {{ color: var(--pine); }}
.inv-same {{ font-family: "Unbounded"; font-weight: 500; font-size: 13pt; line-height: 1.25; color: var(--ink); }}
.inv-cards {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }}
.inv-card {{ display: flex; flex-direction: column; border-radius: 4mm; padding: 4mm 5mm; }}
.inv-card--bat {{ background: var(--paper); border: .3mm solid var(--line); }}
.inv-card--ours {{ background: var(--paper); border: .5mm solid #57ba91; }}   /* white with the site's green edge */
.inv-card h3 {{ font-family: "Unbounded"; font-weight: 500; font-size: 11.3pt; line-height: 1.25; color: var(--ink); }}
.inv-card .cost {{ margin-top: .8mm; font-size: 10.4pt; font-weight: 500; }}
.inv-fig {{ display: grid; grid-template-columns: 34fr 64fr; grid-template-areas: "g t" "f t"; align-content: start; gap: 1.6mm 2.4mm; margin-top: 2.6mm; }}
.inv-fig .g {{ grid-area: g; }}
.inv-fig .t {{ grid-area: t; }}
.inv-fig .f {{ grid-area: f; }}
.inv-fig figcaption {{ margin-bottom: .8mm; font-size: 9pt; font-weight: 600; line-height: 1.2; color: var(--ink); }}
.inv-fig img {{ display: block; width: 100%; border-radius: .6mm; }}
.inv-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.8mm 2.2mm; margin-top: 2.6mm; }}
.inv-grid img {{ display: block; width: 100%; }}
.inv-card .plab {{ margin-top: auto; padding-top: 3mm; font-size: 9.8pt; font-weight: 600; }}
.inv-card .month {{ margin-top: .6mm; font-family: "Unbounded"; font-weight: 500; font-size: 16.5pt; line-height: 1.15; color: var(--ink); }}
.inv-card .month small {{ margin-left: 1.6mm; font-family: "Wix Madefor Text"; font-size: 10.4pt; font-weight: 500; color: var(--text); }}
.inv-card--ours .month {{ color: var(--pine); }}
.inv-card .year {{ margin-top: .8mm; font-size: 10.8pt; font-weight: 600; color: var(--ink); }}
.inv-card--ours .year {{ color: var(--pine); }}
.inv-close .pay {{ font-size: 12pt; font-weight: 700; line-height: 1.4; color: var(--ink); }}
.inv-close .inv-statement {{ margin-top: 1.6mm; font-family: "Unbounded"; font-weight: 500; font-size: 13pt; line-height: 1.3; color: var(--pine); }}
.qr p small {{ display: block; font-family: "Wix Madefor Text"; font-weight: 500; font-size: 8.6pt; color: var(--text); }}
/* page 3: financing */
.page--fin {{ gap: 3mm; justify-content: space-between; }}
.page--fin .top {{ margin-bottom: 0; }}
.fin-head .kicker {{ margin-bottom: 1.8mm; }}
.fin-title {{ font-family: "Unbounded"; font-weight: 500; font-size: 22pt; line-height: 1.12; color: var(--ink); letter-spacing: -.012em; }}
.fin-screen {{ background: var(--deep); color: #dceae4; border-radius: 5mm; padding: 6.5mm 7mm 6mm; }}
.fin-top {{ display: grid; grid-template-columns: max-content 1fr; gap: 9mm; align-items: end; }}
.fin-big {{ font-family: "Unbounded"; font-weight: 300; font-size: 31pt; line-height: 1; color: #ffffff; letter-spacing: -.015em; white-space: nowrap; }}
.fin-big small {{ font-size: 13pt; font-weight: 400; color: #dceae4; letter-spacing: 0; }}
.fin-big-cap {{ margin-top: 2mm; font-size: 9.8pt; line-height: 1.35; font-weight: 600; color: var(--mint); }}
.fin-lead {{ font-size: 10.4pt; line-height: 1.45; color: #dceae4; text-wrap: pretty; }}
.fin-labels, .fin-bar, .fin-halves {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 1.4mm; }}
.fin-labels {{ margin-top: 5mm; }}
.fin-labels span {{ font-size: 9.4pt; font-weight: 600; line-height: 1.25; color: #ffffff; }}
.fin-labels > span::after {{ content: ""; display: block; height: 1.8mm; margin-top: 1.4mm; border: .35mm solid #4f8f7e; border-bottom: 0; border-radius: .8mm .8mm 0 0; }}
.fin-bar {{ height: 9.5mm; margin-top: .8mm; }}
.fin-bar .half {{ display: flex; gap: .6mm; }}
.fin-bar span {{ display: flex; align-items: center; gap: 1.6mm; padding: 0 3mm; font-size: 9.4pt; font-weight: 500; white-space: nowrap; overflow: hidden; }}
.fin-bar b {{ font-family: "Unbounded"; font-weight: 500; font-size: 10pt; }}
.fin-bar .s1 {{ flex: 20 1 0; background: var(--mint); color: var(--deep); border-radius: 2mm 0 0 2mm; }}
.fin-bar .s2 {{ flex: 80 1 0; background: #2b6b5d; color: #ffffff; }}
.fin-bar .s3 {{ flex: 1 1 0; background: #1d5248; color: #ffffff; border-radius: 0 2mm 2mm 0; }}
.fin-halves {{ margin-top: 2.6mm; }}
.fin-halves p {{ font-size: 9.6pt; line-height: 1.4; color: #dceae4; padding-right: 5mm; text-wrap: pretty; }}
.fin-halves b {{ font-weight: 700; color: #ffffff; }}
.fin-ex {{ margin-top: 4mm; padding-top: 3.6mm; border-top: .3mm solid #2c5a51; }}
.fin-ex h3 {{ font-family: "Unbounded"; font-weight: 500; font-size: 11.5pt; line-height: 1.25; color: #ffffff; margin-bottom: 2.6mm; }}
.fin-eq {{ display: grid; grid-template-columns: 1fr auto 1.25fr auto 1fr; gap: 0 4mm; align-items: start; }}
.fin-eq .v {{ font-family: "Unbounded"; font-weight: 300; font-size: 19pt; line-height: 1.05; color: #ffffff; white-space: nowrap; letter-spacing: -.01em; }}
.fin-eq .v small {{ font-size: 10pt; font-weight: 400; color: #dceae4; letter-spacing: 0; }}
.fin-eq .l {{ margin-top: 1.4mm; font-size: 9.2pt; line-height: 1.35; color: #dceae4; text-wrap: pretty; }}
.fin-eq .op {{ font-family: "Unbounded"; font-weight: 300; font-size: 19pt; line-height: 1.05; color: var(--mint); }}
.fin-eq .res .v {{ font-weight: 500; color: var(--mint); }}
.fin-eq .res .l {{ font-weight: 600; color: #ffffff; }}
.fin-basis {{ margin-top: 3mm; font-size: 8.8pt; line-height: 1.38; color: #dceae4; }}
.fin-imp {{ background: #e3f3ea; border: .3mm solid #bfe0cf; border-radius: 4mm; padding: 4.4mm 5mm 4.8mm; }}
.fin-imp h3 {{ display: flex; align-items: center; gap: 2.2mm; font-family: "Unbounded"; font-weight: 500; font-size: 11.5pt; line-height: 1.2; color: var(--ink); margin-bottom: 3.2mm; }}
.fin-imp h3 svg {{ flex: none; width: 6mm; height: 6mm; color: var(--pine); }}
.fin-imp ul {{ list-style: none; display: grid; grid-template-columns: repeat(3, 1fr); }}
.fin-imp li {{ font-size: 9.6pt; line-height: 1.38; color: var(--text); padding: 0 3.2mm; border-left: .3mm solid #bfe0cf; text-wrap: pretty; }}
.fin-imp li:first-child {{ padding-left: 0; border-left: 0; }}
.fin-imp li:last-child {{ padding-right: 0; }}
.fin-imp li b {{ display: block; margin-bottom: 1.2mm; font-family: "Unbounded"; font-weight: 500; font-size: 9.4pt; line-height: 1.25; color: var(--pine); }}
.page--fin .ann p {{ text-wrap: pretty; }}
.fin-opts {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm; }}
.fin-opts h3 {{ font-family: "Unbounded"; font-weight: 500; font-size: 9.6pt; line-height: 1.22; color: var(--ink); margin-bottom: 1.1mm; padding-left: 4.2mm; position: relative; }}
.fin-opts h3::before {{ content: ""; position: absolute; left: 0; top: 1.3mm; width: 2mm; height: 2mm; border-radius: 50%; background: var(--leaf); }}
.fin-opts p {{ font-size: 9.2pt; line-height: 1.36; text-wrap: pretty; padding-left: 4.2mm; color: var(--text); }}
</style></head><body>
<section class="page">
  <div class="top"><img src="{A}assets/img/logo.svg" alt="ECOES JV"><span class="url">franchise.ecoes.eu</span></div>
  {aud}
  <p class="kicker">{esc(t['kicker'])}</p>
  <h1>{esc(t['slogan'])}</h1>
  <figure class="hero"><img src="{img['hero']}" alt=""></figure>
  <p class="intro">{esc(t['intro'])}</p>
  <div class="products">
    <article class="prod"><div class="pic"><img src="{img['mobile']}" alt=""></div><h2>{esc(t['mobile'][0])}</h2><p>{esc(t['mobile'][1])}</p></article>
    <article class="prod"><div class="pic"><img src="{img['box']}" alt=""></div><h2>{esc(t['box'][0])}</h2><p>{esc(t['box'][1])}</p><p class="auto">{esc(t['box_auto'])}</p></article>
  </div>
  <dl class="figs">{''.join(f'<div><dd>{esc(a)}</dd><dt>{esc(b)}</dt></div>' for a, b in t['figs'])}</dl>
</section>
<section class="page page--2">
  <div class="profit">
    <h2>{esc(t['punch'])}</h2>
    <div class="pcols">
      <div class="pcol"><p class="name">ECOES MultiCharger Mobile</p><p class="big">{num(t['mob_month'][1], lang)}<small>EUR</small></p>
        <p class="cap">{esc(mob_sentence)}</p><p class="pay">{esc(q['pay'])}</p>{bars(t['mob_month'])}</div>
      <div class="pcol"><p class="name">ECOES MultiCharger Box</p><p class="big">{num(t['box_month'][1], lang)}<small>EUR</small></p>
        <p class="cap">{esc(box_sent)}</p><p class="pay">{esc(q['pay'])}</p>{bars(t['box_month'])}</div>
    </div>
    <p class="paynote">{esc(t['pay'])}</p>
  </div>
  <div class="reasons">{''.join(f'<div><h3>{esc(h)}</h3><p>{esc(d)}</p></div>' for h, d in reasons)}</div>
  <div class="finance"><h2>{esc(t['fin_title'])}</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in t['fin'])}</ul></div>
  <div class="closing"><p class="lead">{esc(t['lead'])}</p><p class="statement">{esc(t['statement'])}</p></div>
  <div class="cta">
    <div class="ann"><p>{esc(t['ann'][0])}</p><p>{esc(t['ann'][1])}</p>
      <div class="contacts"><span><b>sales@ecoes.eu</b></span><span><b>ecoes@ecoes.eu</b></span>
        <span>{cities[0]}: {phones[0][0]} <b>{phones[0][1]}</b></span><span>{cities[1]}: {phones[1][0]} <b>{phones[1][1]}</b></span></div></div>
    <div class="qr">{qr_svg}<p>{esc(t['preorder'])}<small>franchise.ecoes.eu</small></p></div>
  </div>
</section>
<section class="page page--fin">
  <div class="top"><img src="{A}assets/img/logo.svg" alt="ECOES JV"><span class="url">franchise.ecoes.eu/{'bg/' if L else ''}financing/</span></div>
  <div class="fin-head"><p class="kicker">{esc(t['fin_title'])}</p><h2 class="fin-title">{fx(esc(f['title']))}</h2></div>
  <div class="fin-screen">
    <div class="fin-top"><div><p class="fin-big">{fx(f['big'])}<small> EUR</small></p><p class="fin-big-cap">{fx(esc(f['big_cap']))}</p></div>
      <p class="fin-lead">{fx(esc(f['lead']))}</p></div>
    <div class="fin-labels"><span>{fx(esc(f['halves'][0]))}</span><span>{fx(esc(f['halves'][1]))}</span></div>
    <div class="fin-bar"><div class="half"><span class="s1"><b>10%</b></span><span class="s2"><b>40%</b> {esc(f['segs'][0])}</span></div><div class="half"><span class="s3"><b>50%</b> {fx(esc(f['segs'][1]))}</span></div></div>
    <div class="fin-halves"><p>{fx(f['hw'])}</p><p>{fx(f['lic'])}</p></div>
    <div class="fin-ex"><h3>{fx(esc(f['ex']))}</h3><div class="fin-eq">{eq}</div><p class="fin-basis">{fx(esc(f['basis']))}</p></div>
  </div>
  <div class="fin-imp"><h3>{icon}{esc(f['imp'])}</h3><ul>{''.join(f'<li><b>{fx(esc(a))}</b>{fx(esc(b))}</li>' for a, b in f['imp_points'])}</ul></div>
  <div class="fin-opts">{''.join(f'<div><h3>{fx(esc(a))}</h3><p>{fx(esc(b))}</p></div>' for a, b in f['opts'])}</div>
  <div class="cta">
    <div class="ann"><p>{esc(t['fin_notice'])}</p><p>{fx(esc(f['calc']))}</p></div>
    <div class="qr">{qc_svg}<p>{esc(f['qr'])}<small>franchise.ecoes.eu</small></p></div>
  </div>
</section>
<section class="page page--inv">
  <div class="top"><img src="{A}assets/img/logo.svg" alt="ECOES JV"><span class="url">franchise.ecoes.eu/{'bg/' if L else ''}investors/</span></div>
  <div class="inv-head"><h2 class="inv-kicker">{esc(v['kicker'])}</h2><p class="inv-title">{nb(esc(v['title'])).replace('ECOES MultiCharger Box', '<span class="nw">ECOES MultiCharger Box</span>')}<small>{esc(v['sub'])}</small></p></div>
  <p class="inv-hook">{nb(v['hook'])}</p>
  <table class="inv-table"><colgroup><col class="m"><col class="b"><col></colgroup>
    <thead><tr><th></th><th>{esc(v['cols'][0])}</th><th class="ours">{esc(v['cols'][1])}</th></tr></thead>
    <tbody>{''.join(f'<tr><th>{nb(cell(r[0]))}{"<small>" + esc(r[1]) + "</small>" if r[1] else ""}</th><td><b>{nb(cell(r[2]))}</b>{"<small>" + nb(cell(r[3])) + "</small>" if r[3] else ""}</td><td class="ours"><b>{nb(cell(r[4]))}</b>{"<small>" + nb(cell(r[5])) + "</small>" if r[5] else ""}</td></tr>' for r in v['rows'])}</tbody></table>
  <p class="inv-same">{nb(esc(v['same']))}</p>
  <div class="inv-cards">
    <div class="inv-card inv-card--bat"><h3>{nb(esc(v['bat'][0]))}</h3><p class="cost">{nb(esc(v['bat'][1]))}</p>
      <div class="inv-fig"><figure class="g"><figcaption>{cap(t['inv_fig']['bat-grid'])}</figcaption><img src="{img['bat_pylons']}" alt=""></figure><figure class="t"><figcaption>{cap(t['inv_fig']['bat-trucks'])}</figcaption><img src="{img['bat_trucks']}" alt=""></figure><figure class="f"><figcaption>{cap(t['inv_fig']['bat-trafo'])}</figcaption><img src="{img['bat_trafo']}" alt=""></figure></div>
      <p class="plab">{nb(esc(v['profit']))}</p><p class="month">{nb(esc(v['bat_profit'][0]))}<small>{esc(v['bat_profit'][1])}</small></p><p class="year">{nb(esc(v['bat_profit'][2]))}</p></div>
    <div class="inv-card inv-card--ours"><h3>{nb(esc(v['box'][0])).replace('ECOES MultiCharger Box', '<span class="nw">ECOES MultiCharger Box</span>')}</h3><p class="cost">{nb(esc(v['box'][1]))}</p>
      <div class="inv-grid" role="img" aria-label="{esc(t['inv_grid'])}">{f'<img src="{img["trailer"]}" alt="">' * 12}</div>
      <p class="plab">{nb(esc(v['profit']))}</p><p class="month">{nb(esc(v['box_profit'][0]))}<small>{esc(v['box_profit'][1])}</small></p><p class="year">{nb(esc(v['box_profit'][2]))}</p></div>
  </div>
  <div class="inv-close"><p class="pay">{nb(esc(v['pay']))}</p><p class="inv-statement">{esc(v['statement'])}</p></div>
</section>
</body></html>'''

if __name__ == '__main__':
    img = images()
    for lang in ('bg', 'en'):
        t = texts(lang)
        open(os.path.join(HERE, lang + '.html'), 'w', encoding='utf-8').write(page(lang, t, img))
        print('wrote', lang, '|', t['kicker'][:40], '|', t['punch'][:40], '|', len(t['why']), 'why panes')
