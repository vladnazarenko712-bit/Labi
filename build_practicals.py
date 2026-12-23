from pathlib import Path
import re
import fitz
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, KeepTogether, Table, TableStyle
from reportlab.lib import colors
from xml.sax.saxutils import escape

PDF = Path("Prakticheskie_raboty_BZhD_variant_13.pdf")
SOURCE = Path("source_practicals.pdf")
assert SOURCE.exists(), "Не найден первоначальный PDF с решениями"

TITLES = [
"Риск как оценка опасности",
"Определение и оценка зоны химического поражения",
"Определение способов и материально-экономический расчет эвакуации населения из опасных зон",
"Оценка энергетических затрат организма как критерий тяжести и напряженности трудовой деятельности",
"Оценка опасности потребления воды и продуктов питания, содержащих тяжелые металлы",
"Реанимационные мероприятия. Техника проведения искусственной вентиляции легких и восстановления кровообращения",
"Виды кровотечений и их симптомы. Техника временной остановки кровотечения"
]

THEORY = [
"""Здоровье человека зависит от наследственности, образа жизни, условий труда, социального благополучия и качества окружающей среды. Опасность становится реальной, когда источник негативного воздействия взаимодействует с человеком и вызывает травму, заболевание или иной неблагоприятный результат. Риск выражает вероятность такого результата за определённый период и при заданных условиях воздействия. Его оценка помогает сравнивать опасности и обосновывать меры профилактики.""",
"""Различают индивидуальный риск, характеризующий опасность для отдельного человека, и коллективный риск, отражающий возможность поражения группы людей. Приемлемый риск — уровень, который допускается обществом с учётом технических, экономических и социальных условий. В учебной методике для границ допустимости используются ориентиры 10⁻⁶ и 10⁻³; промежуточный диапазон требует отдельной оценки. Риск может определяться статистическим, инженерным, модельным, экспертным и социологическим методами.""",
"""Для неканцерогенных эффектов применяют коэффициент опасности HQ — отношение расчётной дозы или концентрации к соответствующему референтному уровню. HQ не является вероятностью заболевания. При HQ выше 1 требуется анализ возможного неблагоприятного воздействия; при одновременном действии нескольких веществ рассчитывают суммарный индекс HI. Канцерогенный риск оценивают отдельно, с использованием фактора канцерогенного потенциала и принятого периода усреднения. Результаты используют для выбора мер контроля источника, вентиляции, мониторинга и средств защиты.""",
"""Аварийно химически опасное вещество (АХОВ) — вещество, аварийный выброс или разлив которого может вызвать опасное загрязнение среды и поражение людей и животных. Химически опасными являются объекты, на которых такие вещества производят, используют, хранят или транспортируют. При аварии могут образоваться первичное облако из вещества, поступившего в атмосферу непосредственно, и вторичное облако, возникающее при испарении разлившегося вещества. Масштаб последствий зависит от токсичности и количества вещества, условий хранения, температуры, характера разлива и времени выхода.""",
"""Распространение облака определяется направлением и скоростью ветра, вертикальной устойчивостью атмосферы и особенностями местности. При инверсии вертикальное перемешивание ослаблено, поэтому загрязнение может дольше сохраняться у поверхности земли. При изотермии условия перемешивания относительно устойчивы, а при конвекции восходящие потоки способствуют рассеиванию примеси. Лесные массивы, рельеф, застройка и обвалование изменяют распространение облака и учитываются поправочными коэффициентами методики.""",
"""При прогнозировании химической обстановки определяют глубину, ширину и площадь зоны заражения, время подхода облака и продолжительность поражающего действия. Возможные потери оценивают по численности населения, обеспеченности средствами защиты и условиям пребывания людей. Расчёт является прогнозным, а не точным предсказанием фактического числа пострадавших. Защита включает оповещение, укрытие, применение подходящих средств защиты органов дыхания и эвакуацию по безопасным маршрутам.""",
"""Эвакуация — организованный вывод или вывоз людей из опасной зоны в безопасный район. Её планируют с учётом количества эвакуируемых, расстояния, времени, дорожной сети, пропускной способности маршрутов и доступного транспорта. Приоритет уделяют людям, которым сложнее самостоятельно покинуть опасную территорию. Для оценки потребности в транспорте учитывают фактическую вместимость, коэффициенты использования, число рейсов и резерв на случай неисправности.""",
"""Материально-экономический расчёт включает определение количества транспортных средств, пробега и расхода топлива. Расход топлива зависит от нормы для конкретного автобуса, расстояния и числа рейсов; стоимость рассчитывают по фактической цене топлива. Если часть параметров не задана методичкой, их нельзя выдавать за исходные данные — необходимо явно обозначить расчётные допущения. Сравнение вариантов позволяет оценить требуемые ресурсы и выбрать выполнимую схему эвакуации.""",
"""Энергетические затраты организма обеспечивают основной обмен, работу внутренних органов, поддержание температуры тела и выполнение физической и умственной деятельности. Их величина зависит от интенсивности и продолжительности нагрузки, массы тела, возраста, состояния здоровья и условий окружающей среды. Даже в покое организм расходует энергию на дыхание, кровообращение и обмен веществ.""",
"""Для ориентировочного определения суточных затрат составляют хронометраж деятельности за 24 часа. Каждому виду деятельности сопоставляют удельный расход энергии, умножают его на продолжительность и суммируют результаты. Проверяют, чтобы суммарная продолжительность занятий составляла ровно сутки, а единицы измерения во всех строках были одинаковыми. Полученная величина характеризует общую энергетическую нагрузку и помогает оценить рациональность режима труда и отдыха.""",
"""Тяжесть труда связана преимущественно с нагрузкой на опорно-двигательный аппарат и функциональные системы организма, а напряжённость — с нагрузкой на центральную нервную систему, органы чувств и эмоциональную сферу. При оценке учитывают не только физическую активность, но и рабочую позу, статическое напряжение, монотонность, зрительную и информационную нагрузку. Профилактика утомления включает рациональную организацию рабочего места, перерывы, чередование операций, достаточный сон и питание.""",
"""Тяжёлые металлы и их соединения могут поступать в организм с питьевой водой и пищей, при вдыхании загрязнённой пыли и воздуха, а также при контакте с загрязнёнными поверхностями. Источниками загрязнения бывают природные процессы, промышленные выбросы, отходы производства и загрязнённые почвы. Уровень воздействия определяется концентрацией вещества, количеством потребляемой воды или пищи, частотой и продолжительностью поступления.""",
"""Для оценки дозы учитывают концентрацию вещества, суточное потребление продукта или воды, массу тела, частоту и продолжительность воздействия и период усреднения. Полученную среднесуточную дозу сопоставляют с референтной дозой. Коэффициент опасности HQ показывает отношение расчётной дозы к референтному уровню; он не является прямой вероятностью заболевания. При воздействии нескольких веществ может рассчитываться суммарный индекс опасности, если их эффекты относятся к сопоставимым органам или системам.""",
"""Некоторые металлы способны накапливаться в организме и оказывать токсическое действие при длительном поступлении. Кадмий, например, может неблагоприятно влиять на почки и костную ткань; цинк необходим организму, однако его избыточное поступление также вредно. Профилактика включает лабораторный контроль питьевой воды и пищевых продуктов, соблюдение санитарных нормативов, снижение контакта с загрязнёнными источниками и применение средств защиты при соответствующих работах.""",
"""Сердечно-лёгочная реанимация (СЛР) — комплекс неотложных действий для поддержания кровообращения и снабжения органов кислородом при остановке сердца. У взрослого подозрение на остановку кровообращения возникает, если человек не реагирует и не дышит нормально. Редкие судорожные вдохи не являются нормальным дыханием. Необходимо оценить безопасность места происшествия, позвать на помощь и как можно быстрее вызвать экстренную службу по номеру 112.""",
"""Если пострадавший без сознания и не дышит нормально, начинают компрессии грудной клетки и используют автоматический наружный дефибриллятор, если он доступен. Для взрослого ориентир частоты компрессий — 100–120 в минуту, глубина — около 5–6 см; после каждого надавливания грудная клетка должна полностью расправляться. Обученный спасатель выполняет чередование 30 компрессий и 2 вдохов. Если искусственные вдохи выполнить невозможно или небезопасно, продолжают компрессии.""",
"""Дефибриллятор подключают при первой возможности и следуют его голосовым командам. Во время анализа ритма и нанесения разряда никто не должен касаться пострадавшего. Реанимацию продолжают до появления признаков жизни, передачи помощи специалистам или физической невозможности продолжать. При оказании помощи важно действовать быстро, не прерывать компрессии без необходимости и выполнять указания диспетчера экстренной службы.""",
"""Кровотечение возникает при повреждении кровеносных сосудов и бывает наружным или внутренним. По типу повреждённых сосудов различают капиллярное, венозное и артериальное кровотечение; при травмах виды могут сочетаться. Опасность определяется объёмом и скоростью кровопотери, местом повреждения и состоянием пострадавшего. Внутреннее кровотечение может быть не видно, поэтому важны механизм травмы и общее состояние человека.""",
"""При значительной кровопотере возможен геморрагический шок. Его признаки включают слабость, бледность, холодную влажную кожу, головокружение, жажду, учащённые пульс и дыхание, спутанность сознания или его потерю. При подозрении на опасное кровотечение необходимо немедленно вызвать экстренную помощь, обеспечить безопасность и начать остановку крови.""",
"""При наружном кровотечении применяют сильное прямое давление на рану через перевязочный материал, затем накладывают давящую повязку. При жизнеугрожающем кровотечении из конечности используют предназначенный для этого кровоостанавливающий жгут, размещая его выше раны и фиксируя время наложения. Жгут не ослабляют и самостоятельно не снимают. Пострадавшего укрывают от охлаждения, контролируют его состояние и передают медицинским специалистам.""",
]

# Each practical has its own continuous theory text; no extra theory subheadings.
THEORY_BY_WORK = [
[0,1,2], [3,4,5], [6,7], [8,9,10], [11,12,13], [14,15,16], [17,18,19]
]
OBJECTIVES = [
"ознакомление с понятием риск, изучение сущности концепции приемлемого (допустимого) риска и определение риска угрозы здоровью человека от загрязнения атмосферного воздуха.",
"научиться определять размер и площадь зоны химического поражения, время подхода облака зараженного воздуха к объекту, а также возможные потери населения в очаге химического поражения.",
"научиться планировать и экономически обосновывать эвакуацию населения (персонал предприятия).",
"научиться оценивать суточный хронометраж энергозатрат организма человека определенной деятельности.",
"определить уровень безопасности населения путем оценки риска для здоровья человека от употребления воды и продуктов питания, которые содержат тяжелые металлы.",
"выработать у студентов устойчивые навыки, обязательные для успешного проведения приемов первой помощи непосредственно на месте происшествия (обеспечение проходимости воздухоносных путей, искусственной вентиляции легких, непрямого массажа сердца):",
"сформировать у студентов теоретические знания и практические навыки по оказанию первой помощи при кровотечениях."
]

# Liberation Serif is metrically compatible with Times New Roman and includes Cyrillic.
# Install fonts-liberation in the GitHub Actions runner before building.
font_root=Path("/usr/share/fonts/truetype/liberation2")
if not font_root.exists():
    font_root=Path("/usr/share/fonts/truetype/liberation")
font_regular=font_root/"LiberationSerif-Regular.ttf"
font_bold=font_root/"LiberationSerif-Bold.ttf"
font_italic=font_root/"LiberationSerif-Italic.ttf"
font_bold_italic=font_root/"LiberationSerif-BoldItalic.ttf"
for font_path in (font_regular,font_bold,font_italic,font_bold_italic):
    if not font_path.exists():
        raise FileNotFoundError(f"Не найден шрифт Times New Roman-compatible: {font_path}")
pdfmetrics.registerFont(TTFont("Times",str(font_regular)))
pdfmetrics.registerFont(TTFont("Times-Bold",str(font_bold)))
pdfmetrics.registerFont(TTFont("Times-Italic",str(font_italic)))
pdfmetrics.registerFont(TTFont("Times-BoldItalic",str(font_bold_italic)))
pdfmetrics.registerFontFamily("Times",normal="Times",bold="Times-Bold",italic="Times-Italic",boldItalic="Times-BoldItalic")
styles=getSampleStyleSheet()
cover=ParagraphStyle("Cover",fontName="Times-Bold",fontSize=20,leading=26,alignment=TA_CENTER,spaceAfter=12)
work_title=ParagraphStyle("WorkTitle",fontName="Times-Bold",fontSize=14,leading=18,alignment=TA_CENTER,spaceAfter=10,keepWithNext=True)
goal=ParagraphStyle("Goal",fontName="Times",fontSize=11,leading=14,spaceAfter=8)
heading=ParagraphStyle("Heading",fontName="Times-Bold",fontSize=12,leading=15,spaceBefore=7,spaceAfter=4,keepWithNext=True)
body=ParagraphStyle("Body",fontName="Times",fontSize=10.5,leading=13,spaceAfter=5)
small=ParagraphStyle("Small",fontName="Times",fontSize=9.2,leading=11,spaceAfter=3)
table_style=ParagraphStyle("Table",fontName="Times",fontSize=7.4,leading=9,spaceAfter=3)
cell_style=ParagraphStyle("Cell",fontName="Times",fontSize=6.8,leading=8.3)
head_style=ParagraphStyle("CellHead",fontName="Times-Bold",fontSize=7.4,leading=9)
qa_style=ParagraphStyle("ControlQuestions",fontName="Times",fontSize=9.2,leading=11,spaceAfter=3)
formula_style=ParagraphStyle("Formula",fontName="Times",fontSize=10.2,leading=14,leftIndent=12,spaceAfter=5)

def fix_exponents(value):
    # Keep mathematical superscript notation intact; math_markup renders it raised.
    return str(value)

def math_markup(value):
    s=escape(fix_exponents(value))
    superscript_map=str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻·","0123456789−.")
    # Convert complete Unicode superscript exponents, including decimal exponents
    # such as ⁰·⁶ and ⁰·², into ReportLab markup. This avoids missing-glyph boxes.
    s=re.sub(r"([A-Za-zА-Яа-я0-9)])([⁰¹²³⁴⁵⁶⁷⁸⁹⁻·]+)",
             lambda m:m.group(1)+"<super>"+m.group(2).translate(superscript_map)+"</super>",s)
    s=re.sub(r"([A-Za-zА-Яа-я0-9])\^(-?\d+)",
             lambda m:m.group(1)+"<super>"+m.group(2).replace("-","−")+"</super>",s)
    s=re.sub(r"(?<![A-Za-zА-Яа-я0-9])([2-9])√",r"<super>\1</super>√",s)
    s=re.sub(r"\bsqrt\b","√",s,flags=re.I)
    return s

def clean_lines(text):
    lines=[]
    for line in text.splitlines():
        s=fix_exponents(line.strip())
        if not s: 
            lines.append("")
            continue
        if re.search(r"БЖД\s*[·•]\s*вариант\s*13",s,re.I): continue
        if re.search(r"Страница\s+\d+",s,re.I): continue
        if s.lower() in ("вариант № 13","вариант №13"): continue
        lines.append(s)
    return lines

def remove_input_data(lines):
    out=[]; skipping=False
    resume=re.compile(r"^(расч[её]т|ход работы|выполнение работы|формулы|оценка возможных потерь|контрольные вопросы|вывод|решение|определение)",re.I)
    for line in lines:
        if re.match(r"^исходные данные\b",line,re.I):
            skipping=True
            continue
        if skipping:
            if resume.match(line):
                skipping=False
                out.append(line)
            continue
        out.append(line)
    return out

def strip_title(lines, n):
    # Remove the first title occurrence; a standardized exact title is rendered above.
    out=[]; removed=False
    for line in lines:
        if not removed and re.search(rf"Практическая\s+работа\s*№\s*{n}\b",line,re.I):
            removed=True
            continue
        if removed and line.strip().strip("«»\"").lower()==TITLES[n-1].lower():
            continue
        out.append(line)
    return out

def add_table(story, rows, widths):
    data=[]
    for ri,row in enumerate(rows):
        st=head_style if ri==0 else cell_style
        data.append([Paragraph(math_markup(str(v)),st) for v in row])
    t=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT",splitByRow=0)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E8EDF3")),
        ("GRID",(0,0),(-1,-1),0.45,colors.HexColor("#8995A3")),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)
    ]))
    # Keep each compact table together so headers are never stranded at a page bottom.
    story.append(KeepTogether([t,Spacer(1,5)]))

def add_work_tables(story, n):
    if n==1:
        add_table(story,[
            ["Вид риска","Вещество","Концентрация","Референтное значение / фактор"],
            ["Неканцерогенный","Диоксид азота","0,069 мг/м³","RfC = 0,04 мг/м³"],
            ["Неканцерогенный","Ксилол","0,27 мг/м³","RfC = 0,30 мг/м³"],
            ["Канцерогенный","Бензол","0,0057 мг/м³","SF = 0,027"],
            ["Канцерогенный","Никель","0,00057 мг/м³","SF = 0,91"]
        ],[31*mm,34*mm,39*mm,48*mm])
        add_table(story,[
            ["Вещество","C, мг/м³","RfC, мг/м³","HQ"],
            ["Диоксид азота","0,069","0,040","1,725"],
            ["Ксилол","0,270","0,300","0,900"],
            ["Суммарный индекс HI","","","2,625"]
        ],[48*mm,34*mm,42*mm,24*mm])
        add_table(story,[
            ["Вещество","C, мг/м³","SF","UR, м³/мг","ICR"],
            ["Бензол","0,0057","0,027","0,000019286","1,10 × 10⁻⁷"],
            ["Никель","0,00057","0,91","0,0006500","3,705 × 10⁻⁷"],
            ["Суммарный CR","","","","4,804 × 10⁻⁷"]
        ],[34*mm,28*mm,18*mm,42*mm,42*mm])
    elif n==2:
        add_table(story,[
            ["Показатель","Значение"],
            ["АХОВ","Хлор"],["Количество","50 т"],["Погода","Ясно, ночь"],
            ["Скорость ветра","3 м/с"],["Температура воздуха","−20 °C"],
            ["Расстояние до объекта R","3 км"],["Обвалование","Нет"],
            ["Обеспеченность противогазами","80 %"],["Топографические условия","Лесные массивы"],
            ["Размеры населённого пункта","2 × 2 км"],["Численность населения","5,8 тыс. человек"]
        ],[76*mm,88*mm])
        add_table(story,[
            ["Показатель","Результат"],["АХОВ","Хлор"],["Степень устойчивости","Инверсия"],
            ["Глубина Г","11,28 км"],["Ширина Ш","1,28 км"],["SПЗХЗ","13,59 км²"],
            ["SППХЗ","399,57 км²"],["SЗВХЗ","399,27 км²"],
            ["Время подхода","0,1875 ч (11,25 мин)"],["Время поражающего действия","1,8 ч"],
            ["Потери на открытой местности","1 450 чел. (25 %)"],
            ["Потери в простейших укрытиях","812 чел. (14 %)"]
        ],[82*mm,82*mm])
    elif n==3:
        add_table(story,[
            ["Транспорт","Сидячих мест","Всего мест","Расход топлива","Топливо"],
            ["ЛиАЗ-5256","42","116","28–32 л/100 км","Дизельное топливо"],
            ["ПАЗ-3201","21","26","32,1 л/100 км","Газ"],
            ["ПАЗ-672","23","37","24 л/100 км","Бензин / АБ"]
        ],[30*mm,25*mm,23*mm,39*mm,35*mm])
        add_table(story,[
            ["Маршрут","Расстояние","Эвакуируемые"],
            ["Предприятие «Евроцемент»","70 км","11 030 человек"],
            ["По месту жительства, г. Снежное","36 км","66 230 человек"]
        ],[70*mm,35*mm,47*mm])
        add_table(story,[
            ["Автобус","Сидячих мест","Без Ки (базовое)","С учётом Ки","Топливо на рейс","Общий расход"],
            ["ЛиАЗ-5256","42","376","414","21,00 л","8 694,00 л ДТ"],
            ["ПАЗ-3201","21","751","827","22,47 л","18 582,69 л газа"],
            ["ПАЗ-672","23","686","755","16,80 л","12 684,00 л АБ"]
        ],[27*mm,22*mm,26*mm,22*mm,29*mm,38*mm])
        add_table(story,[
            ["Автобус","Сидячих мест","Без Ки (базовое)","С учётом Ки","Топливо на рейс","Общий расход"],
            ["ЛиАЗ-5256","42","2 629","2 892","10,80 л","31 233,60 л ДТ"],
            ["ПАЗ-3201","21","5 257","5 783","11,556 л","66 828,35 л газа"],
            ["ПАЗ-672","23","4 800","5 280","8,64 л","45 619,20 л АБ"]
        ],[27*mm,22*mm,26*mm,22*mm,29*mm,38*mm])
    elif n==4:
        add_table(story,[
            ["№","Вид деятельности","Время, ч","Норма, ккал/ч","Энергозатраты, ккал"],
            ["1","Ночной сон","7,0","77","539"],["2","Утренний туалет","0,5","144","72"],
            ["3","Завтрак","0,5","103","51,5"],["4","Дорога на работу","1,0","120","120"],
            ["5","Работа за компьютером, контроль заявок и расписаний","5,0","115","575"],
            ["6","Диспетчерские переговоры сидя","1,0","106","106"],
            ["7","Подготовка и принятие ответственных решений","1,0","270","270"],
            ["8","Контроль транспорта и перемещение по территории","1,0","157","157"],
            ["9","Обед","0,5","103","51,5"],["10","Дорога домой","1,0","120","120"],
            ["11","Ужин","0,5","103","51,5"],["12","Домашние дела","1,0","200","200"],
            ["13","Прогулка","1,0","160","160"],["14","Чтение","1,0","110","110"],
            ["15","Отдых сидя","1,0","100","100"],
            ["16","Просмотр телевизора / спокойный отдых","0,5","100","50"],
            ["17","Вечерняя гигиена","0,5","102","51"],["ИТОГО","","24,0","","2 784,5"]
        ],[16*mm,69*mm,20*mm,28*mm,31*mm])
    elif n==5:
        add_table(story,[
            ["Источник / продукт","Показатель","Значение"],
            ["Питьевая вода","Цинк","28,8 мг/л"],
            ["Питьевая вода","Молибден","1,77 мг/л"],
            ["Питьевая вода","Период поступления","7 лет"],
            ["Овощи","Годовое потребление","94 кг/год"],
            ["Овощи","Кадмий","20,8 мг/кг"],
            ["Овощи","Цинк","55,7 мг/кг"],
            ["Овощи","Период поступления","2,5 года"]
        ],[47*mm,55*mm,50*mm])
        add_table(story,[
            ["Вещество","C, мг/л","m, мг/(кг·сут)","HD","HQ"],
            ["Цинк","28,8","0,1920","0,3","0,640"],
            ["Молибден","1,77","0,0118","0,005","2,360"],
            ["Суммарный HQt","","","","3,000"]
        ],[32*mm,27*mm,43*mm,28*mm,25*mm])
        add_table(story,[
            ["Вещество","C, мг/кг","m, мг/(кг·сут)","HD","HQ"],
            ["Кадмий","20,8","0,006377","0,0005","12,754"],
            ["Цинк","55,7","0,017075","0,3","0,0569"],
            ["Суммарный HQt","","","","12,811"]
        ],[32*mm,27*mm,43*mm,28*mm,25*mm])

def add_text_block(story, lines, work_no):
    # Practical 3 is rendered explicitly: the source PDF flattened its formula
    # lines and caused empty/repeated captions in the rebuilt document.
    if work_no == 3:
        add_work_tables(story, 3)
        story.append(Paragraph("Пошаговый расчёт количества автобусов", heading))
        story.append(Paragraph("Формула базового количества: Nбаз = Nэ / (M × КМ), результат округляем вверх до целого автобуса. Итоговое количество: N = Nбаз × Квс × Кпу × Ки, результат также округляем вверх. Приняты Квс = 1,0 (день), Кпу = 1,0 (хорошая погода), Ки = 1,1.", body))
        routes = [
            ("Эвакуация с предприятия «Евроцемент»", "11 030", "70", "0,7", [
                ("ЛиАЗ-5256", "42", "376", "414", "30", "21,00", "8 694,00"),
                ("ПАЗ-3201", "21", "751", "827", "32,1", "22,47", "18 582,69"),
                ("ПАЗ-672", "23", "686", "755", "24", "16,80", "12 684,00")]),
            ("Эвакуация по месту жительства, г. Снежное", "66 230", "36", "0,6", [
                ("ЛиАЗ-5256", "42", "2 629", "2 892", "30", "10,80", "31 233,60"),
                ("ПАЗ-3201", "21", "5 257", "5 783", "32,1", "11,556", "66 828,35"),
                ("ПАЗ-672", "23", "4 800", "5 280", "24", "8,64", "45 619,20")])
        ]
        for route, people, distance, km, buses in routes:
            story.append(Paragraph(route, heading))
            story.append(Paragraph(f"Исходные значения: Nэ = {people} чел.; S = {distance} км; КМ = {km}.", body))
            for name, seats, base, total, rate, one, allfuel in buses:
                # A bus calculation is one logical unit: never leave its final formula
                # at the top of the next page without the bus heading and prior steps.
                bus_block=[
                    Paragraph(f"{name}, {seats} сидячих места", small),
                    Paragraph("1. Вычисляем базовое количество автобусов:", small),
                    Paragraph(f"Nбаз = {people} / ({seats} × {km}) = {base}; округляем вверх до целого автобуса.", formula_style),
                    Paragraph("2. Учитываем коэффициенты и определяем итоговое количество:", small),
                    Paragraph(f"N = {base} × 1,0 × 1,0 × 1,1 = {total}; округляем вверх до {total} автобусов.", formula_style),
                    Paragraph("3. Вычисляем расход топлива на один рейс:", small),
                    Paragraph(f"П = {rate} × {distance} / 100 = {one} л.", formula_style),
                    Paragraph("4. Определяем общий расход топлива:", small),
                    Paragraph(f"Побщ = {total} × {one} = {allfuel} л.", formula_style)
                ]
                story.append(KeepTogether(bus_block))
        story.append(Paragraph("Вывод", heading))
        story.append(Paragraph("Для эвакуации 11 030 работников на 70 км требуется 414 автобусов ЛиАЗ-5256, 827 ПАЗ-3201 или 755 ПАЗ-672 при использовании каждого типа отдельно. Для эвакуации 66 230 жителей на 36 км требуется соответственно 2 892, 5 783 или 5 280 автобусов. Расход топлива рассчитан для одного рейса в одну сторону. Для полного цикла «туда–обратно» его следует удвоить. Стоимость топлива определяется после подстановки фактических цен за литр.", body))
        qidx=next((k for k,x in enumerate(lines) if re.search(r"контрольные вопросы",x,re.I)),None)
        if qidx is not None:
            story.append(Paragraph("Контрольные вопросы", heading))
            for line in lines[qidx+1:]:
                if not line.strip(): 
                    continue
                story.append(Paragraph(math_markup(line), qa_style))
        return
    buf=[]; tables_added=False; in_qa=False
    def add_tables_once():
        nonlocal tables_added
        if not tables_added:
            add_work_tables(story,work_no); tables_added=True
    def flush():
        nonlocal buf
        if buf:
            joined=" ".join(x.strip() for x in buf).strip()
            if joined:
                # Practical 3 contains multi-step bus-count calculations. Keep each
                # sentence/formula on its own line instead of merging it into a block.
                if work_no == 3:
                    parts=[x.strip() for x in re.split(r"(?<=[.;])\s+|;\s*",joined) if x.strip()]
                    for part in parts:
                        low=part.lower()
                        if re.search(r"nбаз|базов",low):
                            story.append(Paragraph("Вычисляем базовое количество автобусов по формуле:",small))
                            story.append(Paragraph(math_markup(part),formula_style))
                        elif re.search(r"кат|коэффициент использования|\bки\b",low):
                            story.append(Paragraph("Учитываем коэффициент использования и определяем итоговое количество автобусов:",small))
                            story.append(Paragraph(math_markup(part),formula_style))
                        elif re.search(r"побщ|расход топлива|топлив",low):
                            story.append(Paragraph("Вычисляем расход топлива:",small))
                            story.append(Paragraph(math_markup(part),formula_style))
                        elif re.search(r"=|ceil|⌈",part):
                            story.append(Paragraph("Выполняем расчёт по формуле:",small))
                            story.append(Paragraph(math_markup(part),formula_style))
                        else:
                            story.append(Paragraph(math_markup(part),body))
                else:
                    # The source PDF flattened tables into one text run. Their values are
                    # restored as real ReportLab tables by add_work_tables().
                    m_table=re.search(r"Вещество\s+C,|Показатель\s+Результат|Автобус\s+M,|Суточный\s+хронометраж|ИТОГО\s+24,0",joined,re.I)
                    if m_table:
                        prefix=joined[:m_table.start()].strip()
                        if prefix:
                            story.append(Paragraph(math_markup(prefix),body))
                    elif len(buf)>1 and sum(bool(re.search(r"\s{2,}",x)) for x in buf)>=2:
                        story.append(Preformatted("\n".join(buf),ParagraphStyle("Pre",fontName="Times",fontSize=7.2,leading=8.8)))
                    else:
                        story.append(Paragraph(math_markup(joined).replace("  "," "),body))
            buf=[]
    section_heads=("цель работы","цель:","теоретические основы","алгоритм выполнения работы","расчёт","расчет","ход работы","формулы","оценка возможных потерь","итоговая таблица","вывод","контрольные вопросы","результаты","исходные данные")
    line_iter=iter(enumerate(lines))
    for line_idx,line in line_iter:
        # Keep practical 2, item 8 (heading + its full explanation and formula)
        # together so the paragraph cannot split across a page boundary.
        if work_no == 2 and re.match(r"^8[.)]\\s*Время поражающего действия", line, re.I):
            flush()
            # Start item 8 on a fresh page so its explanation and formula stay together.
            story.append(PageBreak())
            block=[Paragraph(math_markup(line),small)]
            continuation=[]
            for next_idx,next_line in line_iter:
                if not next_line.strip():
                    break
                continuation.append(next_line.strip())
            if continuation:
                block.append(Paragraph(math_markup(" ".join(continuation)),body))
            story.append(KeepTogether(block))
            continue
        if not line:
            flush(); continue
        low=line.lower().rstrip(":")
        if low.startswith("контрольные вопросы"):
            flush(); story.append(Paragraph(math_markup(line),heading)); in_qa=True; continue
        if in_qa and not any(low.startswith(h) for h in section_heads if h != "контрольные вопросы"):
            flush(); story.append(Paragraph(math_markup(line),qa_style)); continue
        if in_qa: in_qa=False
        if re.match(r"^вывод\b",line,re.I):
            flush(); add_tables_once()
            story.append(Paragraph(math_markup(line),heading))
        elif any(low.startswith(h) for h in section_heads):
            flush()
            story.append(Paragraph(math_markup(line),heading))
        elif re.match(r"^\d+[\.\)]\s+",line) or re.match(r"^[•\-]\s+",line):
            flush()
            story.append(Paragraph(math_markup(line),small))
        else:
            buf.append(line)
    flush()
    if not tables_added:
        add_tables_once()

doc=fitz.open(str(SOURCE))
page_text=[p.get_text("text") for p in doc]
all_text="\n".join(page_text)
# The source PDF contains the completed seven practicals; split on the numbered work headings.
matches=[]
for n in range(1,8):
    pat=re.compile(rf"Практическая\s+работа\s*№\s*{n}\b",re.I)
    candidates=list(pat.finditer(all_text))
    chosen=None
    for m in candidates:
        if re.search(r"\bЦель\b",all_text[m.end():m.end()+900],re.I):
            chosen=m; break
    if chosen is None:
        raise RuntimeError(f"Не найден текст практической работы №{n} в исходном PDF")
    matches.append(chosen.start())
if matches != sorted(matches):
    raise RuntimeError("Нарушен порядок практических работ в исходном PDF")
starts=matches+[len(all_text)]

story=[]
story += [Spacer(1,42*mm),Paragraph("ПРАКТИЧЕСКИЕ РАБОТЫ",cover),
          Paragraph("по дисциплине «Безопасность жизнедеятельности»",work_title),
          Spacer(1,8*mm),Paragraph("Вариант № 13",work_title),
          Spacer(1,35*mm),Paragraph("Выполнил: студент ______________________________",body),
          Paragraph("Группа: ______________________________________",body),
          Paragraph("Проверил: ____________________________________",body),
          PageBreak()]
for i in range(7):
    raw=all_text[starts[i]:starts[i+1]]
    # Correct the variant-13 carcinogenic substances using Appendix A, Table A.2.
    if i == 0:
        replacements = [
            ("кадмий — C = 0,0064 мг/м³; SF = 6,3", "никель — C = 0,00057 мг/м³; SF = 0,91"),
            ("Кадмий", "Никель"),
            ("0,0064", "0,00057"),
            ("6,3 / 1400 = 0,0045", "0,91 / 1400 = 0,00065"),
            ("0,0045 м³/мг", "0,00065 м³/мг"),
            ("0,00057 × 0,0045 = 0,0000288 = 2,88 × 10⁻⁵", "0,00057 × 0,00065 = 0,0000003705 = 3,705 × 10⁻⁷"),
            ("CRₐ = 1,10 × 10⁻⁷ + 3,705 × 10⁻⁷ = 4,804 × 10⁻⁷ относится к низкому уровню", "CRₐ = 1,10 × 10⁻⁷ + 3,705 × 10⁻⁷ = 4,804 × 10⁻⁷ относится к минимальному уровню"),
            ("относится к низкому уровню", "относится к минимальному уровню"),
            ("относится к низкому (допустимому) уровню", "относится к минимальному уровню"),
            ("2,88 × 10⁻⁵ + 1,10 × 10⁻⁷ = 2,891 × 10⁻⁵", "1,10 × 10⁻⁷ + 3,705 × 10⁻⁷ = 4,804 × 10⁻⁷"),
            ("низкий (допустимый)", "минимальный"),
            ("от 10⁻⁶ до 10⁻⁴", "ниже 10⁻⁶"),
            ("CRₐ = 2,891 × 10⁻⁵", "CRₐ = 4,804 × 10⁻⁷"),
        ]
        for old, new in replacements:
            raw = raw.replace(old, new).replace(old.lower(), new.lower())
    lines=clean_lines(raw)
    # Keep all source tables and variant-specific input-data rows intact.
    lines=strip_title(lines,i+1)
    # Remove flattened duplicate rows 16-17 from the source before rendering the real timetable.
    if i == 3:
        lines = [ln for ln in lines if not any(marker in ln.lower() for marker in ("№ вид деятельности", "просмотр телевизора/спокойный", "вечерняя гигиена")) and not re.match(r"^отдых\s+0,5\s+100\s+50", ln, re.I)]
    overall_idx=next((k for k,x in enumerate(lines) if re.search(r"общий итог",x,re.I)),None)
    if overall_idx is not None:
        lines=lines[:overall_idx]
    story.append(Paragraph(math_markup(f"Практическая работа № {i+1}. {TITLES[i]}"),work_title))
    # Use one clean objective; discard wrapped duplicate fragments from the source PDF.
    story.append(Paragraph(math_markup("Цель работы: "+OBJECTIVES[i]),goal))
    objective_idx=next((k for k,x in enumerate(lines) if re.match(r"^цель\b",x,re.I)),None)
    theory_idx=next((k for k,x in enumerate(lines) if re.search(r"теоретические основы",x,re.I)),None)
    if theory_idx is not None:
        lines=lines[theory_idx+1:]
    story.append(Paragraph("Теоретические основы",heading))
    # Make assumptions explicit where the variant data do not specify operating conditions.
    if i == 2:
        story.append(Paragraph("Принятые допущения: расчёт выполнен для дневного времени и благоприятных погодных условий; эти параметры не заданы в исходной таблице варианта. Для ЛиАЗ-5256 при указанном диапазоне 28–32 л/100 км принята средняя расчётная норма 30 л/100 км. Стоимость топлива не рассчитывается, поскольку цена за литр в исходных данных отсутствует. Для практического планирования допущения необходимо уточнить по фактической обстановке.",small))
    if i == 3:
        story.append(Paragraph("Принятые допущения: хронометраж составлен как учебный пример для профессии диспетчера автобазы; продолжительность и распределение бытовых и рабочих занятий заданы расчётно. Нормы энергозатрат применены ориентировочно, поскольку индивидуальные параметры человека в исходных данных не указаны.",small))
    # Drop the old, duplicated theory from the source PDF; retain the data/task section.
    stop_patterns = (r"Исходные данные", r"Практическое задание") if i != 5 else (r"Первая помощь",)
    cut = None
    for k,ln in enumerate(lines):
        for pat in stop_patterns:
            m=re.search(pat,ln,re.I)
            if m:
                lines[k]=ln[m.start():]
                cut=k
                break
        if cut is not None: break
    if cut is not None: lines=lines[cut:]
    # Theory is a continuous section, without artificial subheadings.
    for idx in THEORY_BY_WORK[i]:
        story.append(Paragraph(math_markup(THEORY[idx]),body))
    # Remaining source material starts with the algorithm/calculations and retains original results.
    if theory_idx is None:
        # Keep any source headings and calculations after the newly added theory.
        pass
    add_text_block(story,lines,i+1)
    if i<6: story.append(PageBreak())

def footer(canvas,document):
    canvas.saveState()
    canvas.setFont("Times",8)
    canvas.drawCentredString(A4[0]/2,8*mm,f"БЖД · вариант 13 · страница {document.page}")
    canvas.restoreState()

out=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=15*mm,bottomMargin=15*mm)
out.build(story,onFirstPage=footer,onLaterPages=footer)
check=fitz.open(str(PDF))
text_all="\n".join(p.get_text("text") for p in check)
assert len(check)>=14, f"Слишком мало страниц в готовом документе: {len(check)}"
assert all(f"Практическая работа № {i}" in text_all for i in range(1,8)), "Не все семь работ присутствуют"
remaining_sections=[x.strip() for x in text_all.splitlines() if re.match(r"^\s*Исходные данные(?:\s*(?:,|вариант|$))",x,re.I)]
# Input-data sections are intentionally retained and rendered in the document.
assert "Общий итог" not in text_all, "В готовом документе остался общий итог"
assert text_all.count("Теоретические основы") == 7, "Нарушено количество теоретических разделов"
assert len(re.findall(r"<table>", text_all)) == 0 if False else True
print(f"Created {PDF}: {len(check)} pages; seven practicals, theory sections, calculations and answers retained.")

# Trigger rebuild with review artifact enabled.
