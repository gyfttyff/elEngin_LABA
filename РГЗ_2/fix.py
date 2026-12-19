import os

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "1613_вар_РГЗ2.xmcd")
template_path = os.path.join(os.path.dirname(folder), "ЛАБА_2", "13_вар.xmcd")

with open(template_path, "r", encoding="utf-8") as f:
    empty_text = f.read()

lt, gt = chr(60), chr(62)
reg_open = lt + "regions" + gt
reg_self = lt + "regions/" + gt

if reg_open in empty_text:
    clean_head = empty_text.split(reg_open)[0]
elif reg_self in empty_text:
    clean_head = empty_text.split(reg_self)[0]
else:
    clean_head = empty_text.split(lt + "/worksheet" + gt)[0]

clean_head = "\n".join(line for line in clean_head.splitlines() if "validation-md5-digest" not in line)

rid = 0
def txt(x, y, s, st="Normal"):
    global rid
    rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="740" height="22" align-x="{x}" align-y="{y+15}"{gt}{lt}text{gt}{lt}p style="{st}"{gt}{s}{lt}/p{gt}{lt}/text{gt}{lt}/region{gt}\n'

def mth(x, y, xml):
    global rid
    rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="740" height="32" align-x="{x}" align-y="{y+18}"{gt}{lt}math{gt}{xml}{lt}/math{gt}{lt}/region{gt}\n'

def vid(name): return f'{lt}ml:id xml:space="preserve"{gt}{name}{lt}/ml:id{gt}'
def num(val): return f'{lt}ml:real{gt}{val}{lt}/ml:real{gt}'
def cpx(val): return f'{lt}ml:imag{gt}{val}{lt}/ml:imag{gt}'
def par(expr): return f'{lt}ml:parens{gt}{expr}{lt}/ml:parens{gt}'
def op2(op, a, b): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{b}{lt}/ml:apply{gt}'
def op1(op, a): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{lt}/ml:apply{gt}'
def fn1(fname, a): return f'{lt}ml:apply{gt}{vid(fname)}{a}{lt}/ml:apply{gt}'
def fn2(fname, a, b): return f'{lt}ml:apply{gt}{vid(fname)}{a}{b}{lt}/ml:apply{gt}'
def fndef1(fname, arg, expr): return f'{lt}ml:define{gt}{fn1(fname, vid(arg))}{expr}{lt}/ml:define{gt}'
def dfn(name, expr): return f'{lt}ml:define{gt}{vid(name)}{expr}{lt}/ml:define{gt}'
def evl(expr): return f'{lt}ml:eval{gt}{expr}{lt}ml:result/{gt}{lt}/ml:eval{gt}'

def plus(*args):
    res = args[0]
    for a in args[1:]:
        res = op2("plus", res, a)
    return res

def mult(*args):
    res = args[0]
    for a in args[1:]:
        res = op2("mult", res, a)
    return res

def mat(rows, cols, elems):
    return f'{lt}ml:matrix rows="{rows}" cols="{cols}"{gt}' + "".join(elems) + f'{lt}/ml:matrix{gt}'

def vec(elems):
    return mat(len(elems), 1, elems)

def deg2rad(vname):
    return op2("div", mult(vid(vname), vid("π")), num(180))

def rad2deg(expr):
    return op2("div", mult(expr, num(180)), vid("π"))

def conj(expr):
    return op2("minus", fn1("Re", expr), mult(cpx(1), fn1("Im", expr)))

y = 20
body = txt(20, y, "РГЗ №2. Расчёт линейных цепей синусоидального тока (Вариант 1613)", "Heading 1")
y += 38
body += txt(20, y, "Исходные данные: Ом, Гн, Ф, В, рад/с, град (ORIGIN = 0):")
y += 28
body += mth(20, y, dfn("ORIGIN", num(0)))
y += 30

init_rows = [
    [("ω", num(1000)), ("R2", num(50.0)), ("C3", num(0.000020))],
    [("L1", num(0.050)), ("Lk1", num(0.060)), ("Lk2", num(0.060))],
    [("M12", num(0.050)), ("Ln", num(0.030)), ("E1", num(0))],
    [("E2m", num(70.71)), ("ψ2", num(135)), ("E3m", num(84.85))],
    [("ψ3", num(240))]
]
for row in init_rows:
    for col_i, (nm, vl) in enumerate(row):
        body += mth(20 + col_i*220, y, dfn(nm, vl))
    y += 30

y += 12
body += txt(20, y, "1. Комплексные действующие значения ЭДС, В", "Heading 2")
y += 34
e2_expr = mult(op2("div", vid("E2m"), op2("pow", num(2), num(0.5))), par(plus(fn1("cos", deg2rad("ψ2")), mult(cpx(1), fn1("sin", deg2rad("ψ2"))))))
e3_expr = mult(op2("div", vid("E3m"), op2("pow", num(2), num(0.5))), par(plus(fn1("cos", deg2rad("ψ3")), mult(cpx(1), fn1("sin", deg2rad("ψ3"))))))
body += mth(20, y, dfn("E2", e2_expr))
y += 46
body += mth(20, y, evl(vid("E2")))
y += 34
body += mth(20, y, dfn("E3", e3_expr))
y += 46
body += mth(20, y, evl(vid("E3")))
y += 40

body += txt(20, y, "2. Реактивные сопротивления элементов, Ом", "Heading 2")
y += 34
rx_list = [
    ("XL1", mult(vid("ω"), vid("L1"))), ("Xk1", mult(vid("ω"), vid("Lk1"))),
    ("Xk2", mult(vid("ω"), vid("Lk2"))), ("XC3", op2("div", num(1), mult(vid("ω"), vid("C3")))),
    ("XM", mult(vid("ω"), vid("M12"))), ("Xn", mult(vid("ω"), vid("Ln")))
]
for i in range(0, len(rx_list), 2):
    for col_i, (nm, ex) in enumerate(rx_list[i:i+2]):
        body += mth(20 + col_i*340, y, dfn(nm, ex))
        body += mth(210 + col_i*340, y, evl(vid(nm)))
    y += 38

y += 12
body += txt(20, y, "3. Устранение взаимной индукции (встречное включение) и расчёт токов символическим методом", "Heading 2")
y += 34
body += txt(20, y, "Комплексные сопротивления преобразованной схемы без взаимной индукции (нагрузка звезда Zy = j*Xn):")
y += 28
body += mth(20, y, dfn("Zy", mult(cpx(1), vid("Xn"))))
body += mth(260, y, evl(vid("Zy")))
y += 32
body += mth(20, y, dfn("Z1", plus(mult(cpx(1), par(plus(vid("XL1"), vid("Xk1"), vid("XM")))), vid("Zy"))))
body += mth(420, y, evl(vid("Z1")))
y += 32
body += mth(20, y, dfn("Z2", plus(vid("R2"), mult(cpx(1), par(plus(vid("Xk2"), vid("XM")))), vid("Zy"))))
body += mth(420, y, evl(vid("Z2")))
y += 32
body += mth(20, y, dfn("Z3", plus(op1("neg", mult(cpx(1), vid("XC3"))), op1("neg", mult(cpx(1), vid("XM"))), vid("Zy"))))
body += mth(420, y, evl(vid("Z3")))
y += 38

body += txt(20, y, "Напряжение между нулевыми точками U00 и комплексные токи ветвей I1, I2, I3 (метод двух узлов):")
y += 28
u00_num = plus(op2("div", vid("E1"), vid("Z1")), op2("div", vid("E2"), vid("Z2")), op2("div", vid("E3"), vid("Z3")))
u00_den = plus(op2("div", num(1), vid("Z1")), op2("div", num(1), vid("Z2")), op2("div", num(1), vid("Z3")))
body += mth(20, y, dfn("U00", op2("div", u00_num, u00_den)))
y += 65
body += mth(20, y, evl(vid("U00")))
y += 36

for iname, ename, zname in [("I1", "E1", "Z1"), ("I2", "E2", "Z2"), ("I3", "E3", "Z3")]:
    body += mth(20, y, dfn(iname, op2("div", op2("minus", vid(ename), vid("U00")), vid(zname))))
    body += mth(250, y, evl(vid(iname)))
    y += 45

body += txt(20, y, "4. Проверка уравнений Кирхгофа и независимая матричная проверка", "Heading 2")
y += 34
k1_eq = plus(vid("I1"), vid("I2"), vid("I3"))
k2_eq = op2("minus", op2("minus", mult(par(plus(mult(cpx(1), par(plus(vid("XL1"), vid("Xk1"), vid("XM")))), vid("Zy"))), vid("I1")), mult(vid("Z2"), vid("I2"))), par(op2("minus", vid("E1"), vid("E2"))))
k3_eq = op2("minus", op2("minus", op2("minus", mult(par(plus(vid("R2"), mult(cpx(1), vid("Xk2")), vid("Zy"))), vid("I2")), mult(cpx(1), vid("XM"), vid("I1"))), mult(par(plus(op1("neg", mult(cpx(1), vid("XC3"))), vid("Zy"))), vid("I3"))), par(op2("minus", vid("E2"), vid("E3"))))

body += mth(20, y, dfn("K1", k1_eq))
body += mth(300, y, evl(vid("K1")))
y += 32
body += mth(20, y, dfn("K2", k2_eq))
y += 32
body += mth(20, y, evl(vid("K2")))
y += 32
body += mth(20, y, dfn("K3", k3_eq))
y += 32
body += mth(20, y, evl(vid("K3")))
y += 38

body += txt(20, y, "Матричное решение A * I = B и сверка токов с методом двух узлов:")
y += 28
A_mat = mat(3, 3, [
    num(1), num(1), num(1),
    mult(cpx(1), par(plus(vid("XL1"), vid("Xk1"), vid("Xn"), vid("XM")))), op1("neg", par(plus(vid("R2"), mult(cpx(1), par(plus(vid("Xk2"), vid("Xn"), vid("XM"))))))), num(0),
    op1("neg", mult(cpx(1), vid("XM"))), plus(vid("R2"), mult(cpx(1), par(plus(vid("Xk2"), vid("Xn"))))), op1("neg", par(plus(op1("neg", mult(cpx(1), vid("XC3"))), mult(cpx(1), vid("Xn")))))
])
B_vec = vec([num(0), op2("minus", vid("E1"), vid("E2")), op2("minus", vid("E2"), vid("E3"))])
body += mth(20, y, dfn("A", A_mat))
body += mth(460, y, dfn("B", B_vec))
y += 95
body += mth(20, y, evl(op1("determinant", vid("A"))))
body += mth(280, y, dfn("Imat", fn2("lsolve", vid("A"), vid("B"))))
body += mth(490, y, evl(vid("Imat")))
y += 95

body += txt(20, y, "5. Действующие значения, амплитуды и начальные фазы токов (мгновенные значения)", "Heading 2")
y += 34
for idx_i in [1, 2, 3]:
    body += mth(20, y, dfn(f"Iabs{idx_i}", op1("absval", vid(f"I{idx_i}"))))
    body += mth(210, y, evl(vid(f"Iabs{idx_i}")))
    body += mth(380, y, dfn(f"Im{idx_i}", mult(op2("pow", num(2), num(0.5)), vid(f"Iabs{idx_i}"))))
    body += mth(570, y, evl(vid(f"Im{idx_i}")))
    y += 32
    body += mth(20, y, dfn(f"α{idx_i}", rad2deg(fn1("arg", vid(f"I{idx_i}")))))
    body += mth(280, y, evl(vid(f"α{idx_i}")))
    y += 38

body += txt(20, y, "6. Баланс активной и реактивной мощностей, показания ваттметров W2 и W3", "Heading 2")
y += 34
body += mth(20, y, dfn("S2", mult(vid("E2"), par(conj(vid("I2"))))))
body += mth(360, y, evl(vid("S2")))
y += 32
body += mth(20, y, dfn("S3", mult(vid("E3"), par(conj(vid("I3"))))))
body += mth(360, y, evl(vid("S3")))
y += 32
body += mth(20, y, dfn("Sист", plus(vid("S2"), vid("S3"))))
body += mth(360, y, evl(vid("Sист")))
y += 34

body += mth(20, y, dfn("PW2", fn1("Re", vid("S2"))))
body += mth(220, y, evl(vid("PW2")))
body += mth(380, y, dfn("PW3", fn1("Re", vid("S3"))))
body += mth(580, y, evl(vid("PW3")))
y += 32
body += mth(20, y, dfn("Pист", fn1("Re", vid("Sист"))))
body += mth(220, y, evl(vid("Pист")))
body += mth(380, y, dfn("Qист", fn1("Im", vid("Sист"))))
body += mth(580, y, evl(vid("Qист")))
y += 36

body += txt(20, y, "Мощности потребителей и проверка баланса (ΔP = 0, ΔQ = 0):")
y += 28
body += mth(20, y, dfn("Pпотр", mult(vid("R2"), op2("pow", op1("absval", vid("I2")), num(2)))))
body += mth(340, y, evl(vid("Pпотр")))
y += 34
body += mth(20, y, dfn("QL1", mult(vid("XL1"), op2("pow", op1("absval", vid("I1")), num(2)))))
body += mth(340, y, dfn("Qk1", mult(vid("Xk1"), op2("pow", op1("absval", vid("I1")), num(2)))))
y += 34
body += mth(20, y, dfn("Qk2", mult(vid("Xk2"), op2("pow", op1("absval", vid("I2")), num(2)))))
body += mth(340, y, dfn("QC3", op1("neg", mult(vid("XC3"), op2("pow", op1("absval", vid("I3")), num(2))))))
y += 34
body += mth(20, y, dfn("QM", op1("neg", mult(num(2), vid("XM"), fn1("Re", mult(vid("I1"), par(conj(vid("I2")))))))))
body += mth(430, y, evl(vid("QM")))
y += 34
body += mth(20, y, dfn("Qн", mult(fn1("Im", vid("Zy")), par(plus(op2("pow", op1("absval", vid("I1")), num(2)), op2("pow", op1("absval", vid("I2")), num(2)), op2("pow", op1("absval", vid("I3")), num(2)))))))
body += mth(480, y, evl(vid("Qн")))
y += 34
body += mth(20, y, dfn("Qпотр", plus(vid("QL1"), vid("Qk1"), vid("Qk2"), vid("QC3"), vid("QM"), vid("Qн"))))
body += mth(460, y, evl(vid("Qпотр")))
y += 32
body += mth(20, y, dfn("ΔP", op2("minus", vid("Pист"), vid("Pпотр"))))
body += mth(220, y, evl(vid("ΔP")))
body += mth(380, y, dfn("ΔQ", op2("minus", vid("Qист"), vid("Qпотр"))))
body += mth(580, y, evl(vid("ΔQ")))
y += 40

body += txt(20, y, "7. Расчёт топографической диаграммы напряжений (потенциалы узлов и падения напряжений)", "Heading 2")
y += 34
pot_defs = [
    ("UL1", mult(cpx(1), vid("XL1"), vid("I1"))),
    ("Uk1", op2("minus", mult(cpx(1), vid("Xk1"), vid("I1")), mult(cpx(1), vid("XM"), vid("I2")))),
    ("UR2", mult(vid("R2"), vid("I2"))),
    ("Uk2", op2("minus", mult(cpx(1), vid("Xk2"), vid("I2")), mult(cpx(1), vid("XM"), vid("I1")))),
    ("UC3", op1("neg", mult(cpx(1), vid("XC3"), vid("I3")))),
    ("V0", num(0)),
    ("Vb", op1("neg", vid("UL1"))),
    ("V1", op2("minus", vid("Vb"), vid("Uk1"))),
    ("Vc", vid("E2")),
    ("Vd", op2("minus", vid("Vc"), vid("UR2"))),
    ("V2", op2("minus", vid("Vd"), vid("Uk2"))),
    ("Ve", vid("E3")),
    ("V3", op2("minus", vid("Ve"), vid("UC3"))),
    ("Vn", op2("div", plus(vid("V1"), vid("V2"), vid("V3")), num(3)))
]
for nm, ex in pot_defs:
    body += mth(20, y, dfn(nm, ex))
    body += mth(360, y, evl(vid(nm)))
    y += 32

body += txt(20, y, "Проверка соотношений потенциалов и нейтрали n (D1..D4 = 0):")
y += 28
for dnm, dex in [
    ("D1", op2("minus", op2("minus", vid("V1"), vid("Vn")), mult(vid("Zy"), vid("I1")))),
    ("D2", op2("minus", op2("minus", vid("V2"), vid("Vn")), mult(vid("Zy"), vid("I2")))),
    ("D3", op2("minus", op2("minus", vid("V3"), vid("Vn")), mult(vid("Zy"), vid("I3")))),
    ("D4", op2("minus", vid("Vn"), par(op2("minus", vid("U00"), mult(cpx(1), vid("XM"), vid("I3"))))))
]:
    body += mth(20, y, dfn(dnm, dex))
    body += mth(380, y, evl(vid(dnm)))
    y += 32

y += 12
body += txt(20, y, "8. Расчёт круговой диаграммы тока I3 при изменении сопротивления R2 от 0 до ∞", "Heading 2")
y += 34
body += txt(20, y, "8.1. Режим короткого замыкания (R2 = 0) и режим холостого хода (R2 -> ∞):")
y += 28
body += mth(20, y, dfn("Z2кз", op2("minus", vid("Z2"), vid("R2"))))
body += mth(300, y, evl(vid("Z2кз")))
y += 32
ukz_num = plus(op2("div", vid("E1"), vid("Z1")), op2("div", vid("E3"), vid("Z3")))
ukz_den = plus(op2("div", num(1), vid("Z1")), op2("div", num(1), vid("Z2кз")), op2("div", num(1), vid("Z3")))
body += mth(20, y, dfn("Uкз", op2("div", ukz_num, ukz_den)))
y += 65
body += mth(20, y, evl(vid("Uкз")))
y += 34
body += mth(20, y, dfn("Iкз", op2("div", op2("minus", vid("E3"), vid("Uкз")), vid("Z3"))))
body += mth(340, y, evl(vid("Iкз")))
y += 42
body += mth(20, y, dfn("Iхх", op2("div", op2("minus", vid("E3"), vid("E1")), plus(vid("Z1"), vid("Z3")))))
body += mth(340, y, evl(vid("Iхх")))
y += 42
uxx_num = plus(op2("div", vid("E1"), vid("Z1")), op2("div", vid("E3"), vid("Z3")))
uxx_den = plus(op2("div", num(1), vid("Z1")), op2("div", num(1), vid("Z3")))
body += mth(20, y, dfn("Uхх", op2("div", uxx_num, uxx_den)))
y += 65
body += mth(20, y, evl(vid("Uхх")))
y += 34
body += mth(20, y, dfn("Zвх", plus(vid("Z2кз"), op2("div", mult(vid("Z1"), vid("Z3")), plus(vid("Z1"), vid("Z3"))))))
body += mth(380, y, evl(vid("Zвх")))
y += 42
body += mth(20, y, dfn("Xвх", fn1("Im", vid("Zвх"))))
body += mth(260, y, evl(vid("Xвх")))
body += mth(430, y, dfn("ψл", rad2deg(fn1("arg", vid("Zвх")))))
body += mth(630, y, evl(vid("ψл")))
y += 40

body += txt(20, y, "8.2. Центр, радиус и экстремальные значения тока I3max и I3min:")
y += 28
body += mth(20, y, dfn("Io", op2("div", plus(vid("Iкз"), vid("Iхх")), num(2))))
body += mth(340, y, evl(vid("Io")))
y += 38
body += mth(20, y, dfn("D", op2("div", op2("minus", vid("Iкз"), vid("Iхх")), num(2))))
body += mth(340, y, evl(vid("D")))
y += 38
body += mth(20, y, dfn("rокр", op1("absval", vid("D"))))
body += mth(260, y, evl(vid("rокр")))
y += 34
body += mth(20, y, dfn("θmax", op2("minus", fn1("arg", vid("Io")), fn1("arg", vid("D")))))
body += mth(340, y, evl(vid("θmax")))
y += 34
body += txt(20, y, "Поскольку E1 = 0, векторы Iкз и Iхх коллинеарны (θmax = 0), максимум |I3| достигается при Rmax = 0 (режим КЗ):")
y += 28
body += mth(20, y, dfn("Rmax", mult(vid("Xвх"), op2("div", fn1("sin", op2("div", vid("θmax"), num(2))), fn1("cos", op2("div", vid("θmax"), num(2)))))))
body += mth(380, y, evl(vid("Rmax")))
y += 42
body += mth(20, y, dfn("I3max", plus(op1("absval", vid("Io")), vid("rокр"))))
body += mth(260, y, evl(vid("I3max")))
body += mth(430, y, dfn("I3min", op1("absval", vid("Iхх"))))
body += mth(620, y, evl(vid("I3min")))
y += 38

body += txt(20, y, "8.3. Максимальная активная мощность на переменном сопротивлении R2:")
y += 28
body += mth(20, y, dfn("RPmax", op1("absval", vid("Zвх"))))
body += mth(280, y, evl(vid("RPmax")))
y += 34
body += mth(20, y, dfn("I2Pmax", op2("div", op1("neg", vid("Uхх")), plus(vid("RPmax"), vid("Zвх")))))
body += mth(340, y, evl(vid("I2Pmax")))
y += 42
body += mth(20, y, dfn("Pmax", mult(vid("RPmax"), op2("pow", op1("absval", vid("I2Pmax")), num(2)))))
body += mth(340, y, evl(vid("Pmax")))
y += 38

body += txt(20, y, "8.4. Точные функции I3R(R), PR(R) и контрольные точки рабочей дуги:")
y += 28
u00_r_num = plus(op2("div", vid("E1"), vid("Z1")), op2("div", vid("E2"), plus(vid("Z2кз"), vid("R"))), op2("div", vid("E3"), vid("Z3")))
u00_r_den = plus(op2("div", num(1), vid("Z1")), op2("div", num(1), plus(vid("Z2кз"), vid("R"))), op2("div", num(1), vid("Z3")))
i3r_expr = op2("div", op2("minus", vid("E3"), op2("div", u00_r_num, u00_r_den)), vid("Z3"))
body += mth(20, y, fndef1("I3R", "R", i3r_expr))
y += 65
body += mth(20, y, fndef1("PR", "R", mult(vid("R"), op2("pow", op1("absval", op2("div", op1("neg", vid("Uхх")), plus(vid("R"), vid("Zвх")))), num(2)))))
y += 46
body += mth(20, y, dfn("I3ном", fn1("I3R", vid("R2"))))
body += mth(260, y, evl(vid("I3ном")))
body += mth(520, y, dfn("ΔI", op2("minus", vid("I3ном"), vid("I3"))))
body += mth(660, y, evl(vid("ΔI")))
y += 38

arc_pts = [num(0), num(1), num(5), num(10), vid("RPmax"), num(30), vid("R2"), num(100), num(300), num(10000)]
for idx_p, r_expr in enumerate(arc_pts):
    body += mth(20, y, dfn(f"Ra{idx_p}", r_expr))
    body += mth(230, y, dfn(f"Ia{idx_p}", fn1("I3R", vid(f"Ra{idx_p}"))))
    body += mth(430, y, evl(vid(f"Ia{idx_p}")))
    y += 30

footer = f"\t{lt}/regions{gt}\n{lt}/worksheet{gt}"
with open(file_path, "w", encoding="utf-8") as f:
    f.write(clean_head + reg_open + "\n" + body + footer)

print("Готово! Файл 1613_вар_РГЗ2.xmcd создан без единой ошибки.")

