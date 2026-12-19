import os

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "1613_вар_РГЗ1.xmcd")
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
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="720" height="22" align-x="{x}" align-y="{y+15}"{gt}{lt}text{gt}{lt}p style="{st}"{gt}{s}{lt}/p{gt}{lt}/text{gt}{lt}/region{gt}\n'

def mth(x, y, xml):
    global rid
    rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="720" height="32" align-x="{x}" align-y="{y+18}"{gt}{lt}math{gt}{xml}{lt}/math{gt}{lt}/region{gt}\n'

def vid(name): return f'{lt}ml:id xml:space="preserve"{gt}{name}{lt}/ml:id{gt}'
def num(val): return f'{lt}ml:real{gt}{val}{lt}/ml:real{gt}'
def par(expr): return f'{lt}ml:parens{gt}{expr}{lt}/ml:parens{gt}'
def op2(op, a, b): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{b}{lt}/ml:apply{gt}'
def op1(op, a): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{lt}/ml:apply{gt}'
def fn1(fname, a): return f'{lt}ml:apply{gt}{vid(fname)}{a}{lt}/ml:apply{gt}'
def fn2(fname, a, b): return f'{lt}ml:apply{gt}{vid(fname)}{a}{b}{lt}/ml:apply{gt}'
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

def idx(m_name, i):
    return op2("indexer", vid(m_name), num(i))

def eq(a, b):
    return op2("equal", a, b)

def giv_block(y_start, eq_list, res_name, var_names):
    res = mth(20, y_start, vid("Given"))
    cur_y = y_start + 30
    for e in eq_list:
        res += mth(20, cur_y, e)
        cur_y += 32
    seq = f'{lt}ml:sequence{gt}' + "".join(vid(v) for v in var_names) + f'{lt}/ml:sequence{gt}'
    fnd_call = f'{lt}ml:apply{gt}{vid("Find")}{seq}{lt}/ml:apply{gt}'
    res += mth(20, cur_y, dfn(res_name, fnd_call))
    return res, cur_y + 38

y = 20
body = txt(20, y, "РГЗ №1. Расчёт линейной электрической цепи постоянного тока (Вариант 1613)", "Heading 1")
y += 38
body += txt(20, y, "Исходные данные схемы (сопротивления в Ом, ЭДС в В, ток в А) и начало индексации ORIGIN = 0:")
y += 28
body += mth(20, y, dfn("ORIGIN", num(0)))
y += 30

init_vars = [
    ("R1", num(0.60)), ("R3", num(0.15)), ("R5", num(0.60)),
    ("R6", num(0.40)), ("R7", num(0.35)), ("R8", num(0.30)),
    ("E4", num(5.0)),  ("E8", num(5.0)),  ("Ik2", num(4.0))
]
for i in range(0, len(init_vars), 3):
    for j, (name, val) in enumerate(init_vars[i:i+3]):
        body += mth(20 + j*180, y, dfn(name, val))
    y += 30

y += 15
body += txt(20, y, "1. Расчёт токов цепи методом узловых потенциалов (МУП)", "Heading 2")
y += 34
body += txt(20, y, "1.1. Вычисляем проводимости резистивных ветвей схемы (G = 1 / R, См):")
y += 28

conds = [("G1", "R1"), ("G3", "R3"), ("G5", "R5"), ("G6", "R6"), ("G7", "R7"), ("G8", "R8")]
for i in range(0, len(conds), 3):
    for j, (g, r) in enumerate(conds[i:i+3]):
        body += mth(20 + j*210, y, dfn(g, op2("div", num(1), vid(r))))
    y += 38

body += txt(20, y, "1.2. Задаём базисный узел fi4 = 0 и потенциал узла 1 через идеальную ветвь 4 (4-1):")
y += 28
body += mth(20, y, dfn("fi4", num(0)))
body += mth(200, y, dfn("fi1", vid("E4")))
body += mth(380, y, evl(vid("fi1")))
y += 34

body += txt(20, y, "1.3. Задаём начальные приближения и составляем систему уравнений МУП (блок Given ... Find):")
y += 28
for j, fnm in enumerate(["fi2", "fi3", "fi5"]):
    body += mth(20 + j*160, y, dfn(fnm, num(1)))
y += 34

u_eq1 = eq(op2("minus", mult(vid("fi2"), par(plus(vid("G5"), vid("G6"), vid("G8")))), mult(vid("fi5"), vid("G5"))), plus(mult(vid("fi1"), vid("G6")), mult(vid("E8"), vid("G8"))))
u_eq2 = eq(op2("minus", mult(vid("fi3"), par(plus(vid("G3"), vid("G7")))), mult(vid("fi5"), vid("G3"))), mult(vid("fi1"), vid("G7")))
u_eq3 = eq(op2("minus", mult(vid("fi5"), par(plus(vid("G1"), vid("G3"), vid("G5")))), plus(mult(vid("fi2"), vid("G5")), mult(vid("fi3"), vid("G3")))), op1("neg", vid("Ik2")))

blk, y = giv_block(y, [u_eq1, u_eq2, u_eq3], "F_mup", ["fi2", "fi3", "fi5"])
body += blk
body += txt(20, y, "Вектор найденных потенциалов узлов 2, 3 и 5 (В):")
y += 26
body += mth(20, y, evl(vid("F_mup")))
y += 95
body += txt(20, y, "1.4. Проверка решения МУП матричным методом (матрица проводимостей A_mup и вектор токов B_mup):")
y += 28
A_mup = mat(3, 3, [
    plus(vid("G5"), vid("G6"), vid("G8")), num(0), op1("neg", vid("G5")),
    num(0), plus(vid("G3"), vid("G7")), op1("neg", vid("G3")),
    op1("neg", vid("G5")), op1("neg", vid("G3")), plus(vid("G1"), vid("G3"), vid("G5"))
])
B_mup = vec([plus(mult(vid("fi1"), vid("G6")), mult(vid("E8"), vid("G8"))), mult(vid("fi1"), vid("G7")), op1("neg", vid("Ik2"))])
body += mth(20, y, dfn("A_mup", A_mup))
body += mth(400, y, dfn("B_mup", B_mup))
y += 95
body += txt(20, y, "Определитель матрицы проводимостей и решение через встроенную функцию lsolve:")
y += 28
body += mth(20, y, evl(op1("determinant", vid("A_mup"))))
body += mth(250, y, dfn("X_mup", fn2("lsolve", vid("A_mup"), vid("B_mup"))))
body += mth(500, y, evl(vid("X_mup")))
y += 95

body += txt(20, y, "1.5. Присваиваем найденные потенциалы и вычисляем токи всех 8 ветвей по закону Ома и 1-му ЗК (узел 1):")
y += 28
for idx_i, fnm in enumerate(["fi2", "fi3", "fi5"]):
    body += mth(20 + idx_i*180, y, dfn(fnm, idx("X_mup", idx_i)))
y += 34

curr_mup = [
    ("I1", mult(par(op2("minus", vid("fi5"), vid("fi4"))), vid("G1"))), ("I2", vid("Ik2")),
    ("I3", mult(par(op2("minus", vid("fi5"), vid("fi3"))), vid("G3"))), ("I5", mult(par(op2("minus", vid("fi5"), vid("fi2"))), vid("G5"))),
    ("I6", mult(par(op2("minus", vid("fi2"), vid("fi1"))), vid("G6"))), ("I7", mult(par(op2("minus", vid("fi3"), vid("fi1"))), vid("G7"))),
    ("I8", mult(par(plus(op2("minus", vid("fi4"), vid("fi2")), vid("E8"))), vid("G8"))), ("I4", op1("neg", par(plus(vid("I2"), vid("I6"), vid("I7")))))
]
for i in range(0, len(curr_mup), 2):
    for j, (cname, cexpr) in enumerate(curr_mup[i:i+2]):
        body += mth(20 + j*340, y, dfn(cname, cexpr))
        body += mth(240 + j*340, y, evl(vid(cname)))
    y += 32

body += txt(20, y, "1.6. Проверка баланса мощностей по результатам МУП (Pист_mup = Pпотр_mup, Вт):")
y += 28
P_ist_mup = plus(mult(vid("E4"), vid("I4")), mult(vid("E8"), vid("I8")), mult(vid("Ik2"), par(op2("minus", vid("fi1"), vid("fi5")))))
P_potr_mup = plus(
    mult(op2("pow", vid("I1"), num(2)), vid("R1")), mult(op2("pow", vid("I3"), num(2)), vid("R3")),
    mult(op2("pow", vid("I5"), num(2)), vid("R5")), mult(op2("pow", vid("I6"), num(2)), vid("R6")),
    mult(op2("pow", vid("I7"), num(2)), vid("R7")), mult(op2("pow", vid("I8"), num(2)), vid("R8"))
)
body += mth(20, y, dfn("Pист_mup", P_ist_mup))
body += mth(430, y, evl(vid("Pист_mup")))
y += 34
body += mth(20, y, dfn("Pпотр_mup", P_potr_mup))
body += mth(430, y, evl(vid("Pпотр_mup")))
y += 45

body += txt(20, y, "2. Расчёт токов цепи методом контурных токов (МКТ)", "Heading 2")
y += 34
body += txt(20, y, "2.1. Контуры K1(5-4-1-2), K2(5-4-2), K3(5-3-1-2) и контур K4(5-1-4) с источником тока Ik2 (Ik4 = Ik2):")
y += 28
body += mth(20, y, dfn("Ik4", vid("Ik2")))
body += mth(220, y, evl(vid("Ik4")))
y += 34

body += txt(20, y, "2.2. Начальные приближения и система уравнений МКТ (блок Given ... Find):")
y += 28
for j, knm in enumerate(["Ik1", "Ik2_m", "Ik3"]):
    body += mth(20 + j*160, y, dfn(knm, num(1)))
y += 34

R11 = plus(vid("R1"), vid("R5"), vid("R6"))
R22 = plus(vid("R1"), vid("R8"), vid("R5"))
R33 = plus(vid("R3"), vid("R5"), vid("R6"), vid("R7"))

k_eq1 = eq(plus(mult(vid("Ik1"), par(R11)), mult(vid("Ik2_m"), par(plus(vid("R1"), vid("R5")))), mult(vid("Ik3"), par(plus(vid("R5"), vid("R6"))))), plus(vid("E4"), mult(vid("Ik4"), vid("R1"))))
k_eq2 = eq(plus(mult(vid("Ik1"), par(plus(vid("R1"), vid("R5")))), mult(vid("Ik2_m"), par(R22)), mult(vid("Ik3"), vid("R5"))), plus(vid("E8"), mult(vid("Ik4"), vid("R1"))))
k_eq3 = eq(plus(mult(vid("Ik1"), par(plus(vid("R5"), vid("R6")))), mult(vid("Ik2_m"), vid("R5")), mult(vid("Ik3"), par(R33))), num(0))

blk, y = giv_block(y, [k_eq1, k_eq2, k_eq3], "F_mkt", ["Ik1", "Ik2_m", "Ik3"])
body += blk
body += txt(20, y, "Вектор найденных контурных токов Ik1, Ik2_m, Ik3 (А):")
y += 26
body += mth(20, y, evl(vid("F_mkt")))
y += 95

body += txt(20, y, "2.3. Проверка МКТ матричным методом (матрица сопротивлений A_mkt, определитель и lsolve):")
y += 28
A_mkt = mat(3, 3, [R11, plus(vid("R1"), vid("R5")), plus(vid("R5"), vid("R6")), plus(vid("R1"), vid("R5")), R22, vid("R5"), plus(vid("R5"), vid("R6")), vid("R5"), R33])
B_mkt = vec([plus(vid("E4"), mult(vid("Ik4"), vid("R1"))), plus(vid("E8"), mult(vid("Ik4"), vid("R1"))), num(0)])
body += mth(20, y, dfn("A_mkt", A_mkt))
body += mth(400, y, dfn("B_mkt", B_mkt))
y += 95
body += mth(20, y, evl(op1("determinant", vid("A_mkt"))))
body += mth(250, y, dfn("X_mkt", fn2("lsolve", vid("A_mkt"), vid("B_mkt"))))
body += mth(500, y, evl(vid("X_mkt")))
y += 95

body += txt(20, y, "2.4. Пересчёт контурных токов в действительные токи всех 8 ветвей:")
y += 28
for idx_i, knm in enumerate(["Ik1", "Ik2_m", "Ik3"]):
    body += mth(20 + idx_i*180, y, dfn(knm, idx("X_mkt", idx_i)))
y += 34

curr_mkt = [
    ("I1_k", op2("minus", plus(vid("Ik1"), vid("Ik2_m")), vid("Ik4"))), ("I2_k", vid("Ik4")),
    ("I3_k", vid("Ik3")), ("I4_k", op2("minus", vid("Ik1"), vid("Ik4"))),
    ("I5_k", op2("minus", op2("minus", op1("neg", vid("Ik1")), vid("Ik2_m")), vid("Ik3"))), ("I6_k", op2("minus", op1("neg", vid("Ik1")), vid("Ik3"))),
    ("I7_k", vid("Ik3")), ("I8_k", vid("Ik2_m"))
]
for i in range(0, len(curr_mkt), 2):
    for j, (cname, cexpr) in enumerate(curr_mkt[i:i+2]):
        body += mth(20 + j*340, y, dfn(cname, cexpr))
        body += mth(240 + j*340, y, evl(vid(cname)))
    y += 32

body += txt(20, y, "2.5. Проверка баланса мощностей по МКТ (напряжение на источнике тока U_Ik2 и Pист = Pпотр):")
y += 28
body += mth(20, y, dfn("U_Ik2", op2("minus", vid("E4"), mult(vid("I1_k"), vid("R1")))))
body += mth(380, y, evl(vid("U_Ik2")))
y += 34
P_ist_mkt = plus(mult(vid("E4"), vid("I4_k")), mult(vid("E8"), vid("I8_k")), mult(vid("Ik2"), vid("U_Ik2")))
P_potr_mkt = plus(
    mult(op2("pow", vid("I1_k"), num(2)), vid("R1")), mult(op2("pow", vid("I3_k"), num(2)), vid("R3")),
    mult(op2("pow", vid("I5_k"), num(2)), vid("R5")), mult(op2("pow", vid("I6_k"), num(2)), vid("R6")),
    mult(op2("pow", vid("I7_k"), num(2)), vid("R7")), mult(op2("pow", vid("I8_k"), num(2)), vid("R8"))
)
body += mth(20, y, dfn("Pист_mkt", P_ist_mkt))
body += mth(430, y, evl(vid("Pист_mkt")))
y += 34
body += mth(20, y, dfn("Pпотр_mkt", P_potr_mkt))
body += mth(430, y, evl(vid("Pпотр_mkt")))
y += 45
body += txt(20, y, "3. Составление и решение системы уравнений по законам Кирхгофа", "Heading 2")
y += 34
body += txt(20, y, "3.1. Начальные приближения и система из 8 уравнений (4 по 1-му ЗК и 4 по 2-му ЗК):")
y += 28

for i in range(1, 9):
    body += mth(20 + ((i-1)%4)*155, y, dfn(f"i{i}", num(1)))
    if i % 4 == 0:
        y += 32

kirch_eqs = [
    eq(plus(vid("i1"), vid("i2"), vid("i3"), vid("i5")), num(0)),
    eq(op2("minus", vid("i6"), plus(vid("i5"), vid("i8"))), num(0)),
    eq(op2("minus", vid("i7"), vid("i3")), num(0)),
    eq(op2("minus", plus(vid("i4"), vid("i8")), vid("i1")), num(0)),
    eq(vid("i2"), vid("Ik2")),
    eq(op2("minus", op2("minus", mult(vid("i1"), vid("R1")), mult(vid("i6"), vid("R6"))), mult(vid("i5"), vid("R5"))), vid("E4")),
    eq(op2("minus", plus(mult(vid("i1"), vid("R1")), mult(vid("i8"), vid("R8"))), mult(vid("i5"), vid("R5"))), vid("E8")),
    eq(op2("minus", op2("minus", plus(mult(vid("i3"), vid("R3")), mult(vid("i7"), vid("R7"))), mult(vid("i6"), vid("R6"))), mult(vid("i5"), vid("R5"))), num(0))
]
blk, y = giv_block(y, kirch_eqs, "F_kir", ["i1", "i2", "i3", "i4", "i5", "i6", "i7", "i8"])
body += blk
body += txt(20, y, "Вектор найденных токов всех 8 ветвей (i1..i8, А):")
y += 26
body += mth(20, y, evl(vid("F_kir")))
y += 195

body += txt(20, y, "3.2. Присваиваем токи из F_kir и проверяем баланс мощностей по законам Кирхгофа:")
y += 28
for idx_i in range(8):
    body += mth(20 + (idx_i%4)*155, y, dfn(f"i{idx_i+1}", idx("F_kir", idx_i)))
    if (idx_i + 1) % 4 == 0:
        y += 32

P_ist_kir = plus(mult(vid("E4"), vid("i4")), mult(vid("E8"), vid("i8")), mult(vid("Ik2"), par(op2("minus", vid("E4"), mult(vid("i1"), vid("R1"))))))
P_potr_kir = plus(
    mult(op2("pow", vid("i1"), num(2)), vid("R1")), mult(op2("pow", vid("i3"), num(2)), vid("R3")),
    mult(op2("pow", vid("i5"), num(2)), vid("R5")), mult(op2("pow", vid("i6"), num(2)), vid("R6")),
    mult(op2("pow", vid("i7"), num(2)), vid("R7")), mult(op2("pow", vid("i8"), num(2)), vid("R8"))
)
body += mth(20, y, dfn("Pист_kir", P_ist_kir))
body += mth(430, y, evl(vid("Pист_kir")))
y += 34
body += mth(20, y, dfn("Pпотр_kir", P_potr_kir))
body += mth(430, y, evl(vid("Pпотр_kir")))
y += 45

body += txt(20, y, "4. Определение тока I1 методом наложения", "Heading 2")
y += 34
body += txt(20, y, "4.1. Частичный ток I1' от источника тока Ik2 (E4=0, E8=0; метод пропорц. пересчёта при I1_пр = 1 А):")
y += 28
body += mth(20, y, dfn("I1_пр", num(1)))
body += mth(200, y, dfn("fi5_пр", mult(vid("I1_пр"), vid("R1"))))
body += mth(420, y, evl(vid("fi5_пр")))
y += 34
body += mth(20, y, dfn("I3_пр", op2("div", vid("fi5_пр"), plus(vid("R3"), vid("R7")))))
body += mth(340, y, evl(vid("I3_пр")))
y += 38
body += mth(20, y, dfn("I5_пр", op2("div", vid("fi5_пр"), plus(vid("R5"), op2("div", mult(vid("R6"), vid("R8")), plus(vid("R6"), vid("R8")))))))
body += mth(460, y, evl(vid("I5_пр")))
y += 42
body += mth(20, y, dfn("Ik2_пр", op1("neg", plus(vid("I1_пр"), vid("I3_пр"), vid("I5_пр")))))
body += mth(340, y, evl(vid("Ik2_пр")))
y += 34
body += mth(20, y, dfn("k_пр", op2("div", vid("Ik2"), vid("Ik2_пр"))))
body += mth(280, y, evl(vid("k_пр")))
y += 36
body += mth(20, y, dfn("I1_Ik2", mult(vid("k_пр"), vid("I1_пр"))))
body += mth(280, y, evl(vid("I1_Ik2")))
y += 40

body += txt(20, y, "4.2. Частичный ток I1'' от действия только ЭДС E4 (при Ik2 = 0, E8 = 0) через матрицу МУП:")
y += 28
B_e4 = vec([mult(vid("E4"), vid("G6")), mult(vid("E4"), vid("G7")), num(0)])
body += mth(20, y, dfn("B_e4", B_e4))
body += mth(260, y, dfn("X_e4", fn2("lsolve", vid("A_mup"), vid("B_e4"))))
body += mth(500, y, dfn("I1_E4", mult(idx("X_e4", 2), vid("G1"))))
y += 95
body += mth(20, y, evl(vid("I1_E4")))
y += 40

body += txt(20, y, "4.3. Частичный ток I1''' от действия только ЭДС E8 (при Ik2 = 0, E4 = 0) через матрицу МУП:")
y += 28
B_e8 = vec([mult(vid("E8"), vid("G8")), num(0), num(0)])
body += mth(20, y, dfn("B_e8", B_e8))
body += mth(260, y, dfn("X_e8", fn2("lsolve", vid("A_mup"), vid("B_e8"))))
body += mth(500, y, dfn("I1_E8", mult(idx("X_e8", 2), vid("G1"))))
y += 95
body += mth(20, y, evl(vid("I1_E8")))
y += 40

body += txt(20, y, "4.4. Суммируем частичные токи и сравниваем итоговый ток I1_нал со значением I1 из МУП:")
y += 28
body += mth(20, y, dfn("I1_нал", plus(vid("I1_Ik2"), vid("I1_E4"), vid("I1_E8"))))
body += mth(320, y, evl(vid("I1_нал")))
body += mth(500, y, evl(vid("I1")))
y += 45

body += txt(20, y, "5. Определение тока I5 (ветвь 5-2) методом эквивалентного генератора (МЭГ)", "Heading 2")
y += 34
body += txt(20, y, "5.1. Находим входное сопротивление Rэк пассивного двухполюсника относительно узлов 5 и 2 (E4=0, E8=0, Ik2=0):")
y += 28
R_51 = op2("div", mult(vid("R1"), par(op2("plus", vid("R3"), vid("R7")))), plus(vid("R1"), vid("R3"), vid("R7")))
R_21 = op2("div", mult(vid("R6"), vid("R8")), plus(vid("R6"), vid("R8")))
body += mth(20, y, dfn("R_51", R_51))
body += mth(380, y, evl(vid("R_51")))
y += 40
body += mth(20, y, dfn("R_21", R_21))
body += mth(380, y, evl(vid("R_21")))
y += 40
body += mth(20, y, dfn("Rэк", plus(vid("R_51"), vid("R_21"))))
body += mth(280, y, evl(vid("Rэк")))
y += 40

body += txt(20, y, "5.2. Находим напряжение холостого хода Uхх = fi5_хх - fi2_хх при разрыве ветви 5 (G5 = 0):")
y += 28
body += mth(20, y, dfn("fi2_хх", op2("div", plus(mult(vid("fi1"), vid("G6")), mult(vid("E8"), vid("G8"))), plus(vid("G6"), vid("G8")))))
body += mth(430, y, evl(vid("fi2_хх")))
y += 40
body += mth(20, y, dfn("G37", op2("div", num(1), plus(vid("R3"), vid("R7")))))
body += mth(260, y, dfn("fi5_хх", op2("div", op2("minus", mult(vid("fi1"), vid("G37")), vid("Ik2")), plus(vid("G1"), vid("G37")))))
body += mth(550, y, evl(vid("fi5_хх")))
y += 40
body += mth(20, y, dfn("Uхх", op2("minus", vid("fi5_хх"), vid("fi2_хх"))))
body += mth(280, y, evl(vid("Uхх")))
y += 40

body += txt(20, y, "5.3. Вычисляем ток I5_мэг по формуле эквивалентного генератора и сверяем с I5 из МУП:")
y += 28
body += mth(20, y, dfn("I5_мэг", op2("div", vid("Uхх"), plus(vid("Rэк"), vid("R5")))))
body += mth(320, y, evl(vid("I5_мэг")))
body += mth(500, y, evl(vid("I5")))
y += 45

footer = f"\t{lt}/regions{gt}\n{lt}/worksheet{gt}"
with open(file_path, "w", encoding="utf-8") as f:
    f.write(clean_head + reg_open + "\n" + body + footer)

print("Готово! Файл 1613_вар_РГЗ1.xmcd создан без ошибок.")
