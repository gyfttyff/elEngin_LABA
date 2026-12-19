import os

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "13_вар_ЛР3.xmcd")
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
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="680" height="22" align-x="{x}" align-y="{y+15}"{gt}{lt}text{gt}{lt}p style="{st}"{gt}{s}{lt}/p{gt}{lt}/text{gt}{lt}/region{gt}\n'

def mth(x, y, xml):
    global rid
    rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="680" height="32" align-x="{x}" align-y="{y+18}"{gt}{lt}math{gt}{xml}{lt}/math{gt}{lt}/region{gt}\n'

def vid(name): return f'{lt}ml:id xml:space="preserve"{gt}{name}{lt}/ml:id{gt}'
def num(val): return f'{lt}ml:real{gt}{val}{lt}/ml:real{gt}'
def cpx(val): return f'{lt}ml:imag{gt}{val}{lt}/ml:imag{gt}'
def par(expr): return f'{lt}ml:parens{gt}{expr}{lt}/ml:parens{gt}'
def op2(op, a, b): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{b}{lt}/ml:apply{gt}'
def op1(op, a): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{lt}/ml:apply{gt}'
def fn1(fname, a): return f'{lt}ml:apply{gt}{vid(fname)}{a}{lt}/ml:apply{gt}'
def fn2(fname, a, b): return f'{lt}ml:apply{gt}{vid(fname)}{a}{b}{lt}/ml:apply{gt}'
def fndef1(fname, arg, expr): return f'{lt}ml:define{gt}{fn1(fname, vid(arg))}{expr}{lt}/ml:define{gt}'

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

def dfn(name, expr): return f'{lt}ml:define{gt}{vid(name)}{expr}{lt}/ml:define{gt}'
def evl(expr): return f'{lt}ml:eval{gt}{expr}{lt}ml:result/{gt}{lt}/ml:eval{gt}'

body = txt(20, 20, "Лаба №3. Резонанс токов и напряжений (Вариант 13)", "Heading 1")
body += txt(20, 50, "Исходные данные (Вариант 13):")

data = [
    ("E", num(80)),
    ("R1", num(45)),
    ("L1", num(1)),
    ("R2", num(76)),
    ("C2", mult(num(20), op2("pow", num(10), op1("neg", num(6))))),
    ("R3", num(35)),
    ("L3", num(0.242))
]

y = 80
for name, expr in data:
    body += mth(20, y, dfn(name, expr))
    y += 28

body += txt(20, y + 10, "1. Запись формул сопротивлений элементов и ветвей (1-я и 2-я стр. тетради):")
y += 38

w_f = mult(num(2), vid("π"), vid("f"))
xc2_f = op1("neg", mult(cpx(1), op2("div", num(1), mult(num(2), vid("π"), vid("f"), vid("C2")))))
xl1_f = mult(cpx(1), num(2), vid("π"), vid("f"), vid("L1"))
xl3_f = mult(cpx(1), num(2), vid("π"), vid("f"), vid("L3"))

x3_f = op2("plus", vid("R3"), mult(cpx(1), num(2), vid("π"), vid("f"), vid("L3")))
x1_f = op2("plus", vid("R1"), mult(cpx(1), num(2), vid("π"), vid("f"), vid("L1")))
x2_f = op2("minus", vid("R2"), mult(cpx(1), op2("div", num(1), mult(num(2), vid("π"), vid("f"), vid("C2")))))

rek_0 = op2("plus", fn1("X3", vid("f")), op2("div", mult(fn1("X2", vid("f")), fn1("X1", vid("f"))), op2("plus", fn1("X1", vid("f")), fn1("X2", vid("f")))))

for fname, expr in [
    ("w", w_f),
    ("XC2", xc2_f),
    ("XL1", xl1_f),
    ("XL3", xl3_f),
    ("XR1", vid("R1")),
    ("XR2", vid("R2")),
    ("XR3", vid("R3")),
    ("X3", x3_f),
    ("X1", x1_f),
    ("X2", x2_f),
    ("Rэк_исх", rek_0)
]:
    body += mth(20, y, fndef1(fname, "f", expr))
    y += 42
body += txt(20, y + 10, "2. Пошаговое преобразование Rэк(f) и умножение на сопряжённое (2-я и 3-я стр. тетради):")
y += 38

num_raw = mult(par(x1_f), par(x2_f))
den_raw = op2("plus", x1_f, x2_f)
rek_step1 = op2("plus", x3_f, op2("div", num_raw, den_raw))
body += mth(20, y, fndef1("Rэк_шаг1", "f", rek_step1))
y += 65

re_num = op2("plus", mult(vid("R1"), vid("R2")), op2("div", vid("L1"), vid("C2")))
im_num = op2("minus", mult(fn1("w", vid("f")), vid("L1"), vid("R2")), op2("div", vid("R1"), mult(fn1("w", vid("f")), vid("C2"))))
re_den = op2("plus", vid("R1"), vid("R2"))
im_den = op2("minus", mult(fn1("w", vid("f")), vid("L1")), op2("div", num(1), mult(fn1("w", vid("f")), vid("C2"))))

rek_step2 = op2("plus",
    op2("plus", vid("R3"), mult(cpx(1), fn1("w", vid("f")), vid("L3"))),
    op2("div",
        op2("plus", par(re_num), mult(cpx(1), par(im_num))),
        op2("plus", par(re_den), mult(cpx(1), par(im_den)))
    )
)
body += mth(20, y, fndef1("Rэк_шаг2", "f", rek_step2))
y += 65

den_conj = op2("minus", par(re_den), mult(cpx(1), par(im_den)))
den_sq = op2("plus", op2("pow", par(re_den), num(2)), op2("pow", par(im_den), num(2)))

rek_step3 = op2("plus",
    op2("plus", vid("R3"), mult(cpx(1), fn1("w", vid("f")), vid("L3"))),
    op2("div",
        mult(par(op2("plus", par(re_num), mult(cpx(1), par(im_num)))), par(den_conj)),
        den_sq
    )
)
body += mth(20, y, fndef1("Rэк_шаг3", "f", rek_step3))
y += 75

re_top = op2("plus", mult(par(re_den), par(re_num)), mult(par(im_num), par(im_den)))
im_top = op2("minus", mult(par(re_den), par(im_num)), mult(par(re_num), par(im_den)))

re_rek_expr = op2("plus", vid("R3"), op2("div", re_top, den_sq))
im_rek_expr = op2("plus", mult(num(2), vid("π"), vid("f"), vid("L3")), op2("div", im_top, den_sq))

body += txt(20, y, "3. Итоговые Re(Rэк) и Im(Rэк) (как в рамочке на 4-й стр. тетради, с исправленным знаком минус):")
y += 32
body += mth(20, y, fndef1("ReRэк", "f", re_rek_expr))
y += 85
body += mth(20, y, fndef1("ImRэк", "f", im_rek_expr))
y += 95

body += txt(20, y, "4. Диапазон частот fr для графика:")
y += 30
rng_f = f'{lt}ml:range{gt}{num(10)}{num(85)}{lt}/ml:range{gt}'
body += mth(20, y, dfn("fr", rng_f))
y += 38

body += txt(20, y, "ВСТАВИТЬ ГРАФИК В ЭТО ПУСТОЕ МЕСТО НИЖЕ (Вставка - График - Декартов график | По X: fr | По Y: ImRэк(fr), 0)", "Heading 2")
y += 320

body += txt(20, y, "5. Нахождение резонансных частот (пересечения кривой ImRэк(f) с нулём):")
y += 35

body += mth(20, y, dfn("f", num(40)))
body += mth(180, y, dfn("f0_1", fn2("root", fn1("ImRэк", vid("f")), vid("f"))))
body += mth(400, y, evl(vid("f0_1")))
y += 32

body += mth(20, y, dfn("f", num(70)))
body += mth(180, y, dfn("f0_2", fn2("root", fn1("ImRэк", vid("f")), vid("f"))))
body += mth(400, y, evl(vid("f0_2")))
y += 45

def add_calc_block(title, f_var, suf):
    global y
    sec = txt(20, y, title, "Heading 2")
    y += 35

    for xname in ["X1", "X2", "X3", "Rэк_исх"]:
        clean_x = xname.replace("_исх", "")
        sec += mth(20, y, dfn(f"{clean_x}_{suf}", fn1(xname, vid(f_var))))
        sec += mth(260, y, evl(vid(f"{clean_x}_{suf}")))
        y += 28
    y += 10

    sec += txt(20, y, "Токи и напряжения по схеме в тетради (комплекс | модуль | фаза в град.):")
    y += 28
    i3 = op2("div", vid("E"), vid(f"Rэк_{suf}"))
    u3 = mult(vid(f"I3_{suf}"), vid(f"X3_{suf}"))
    u12 = op2("minus", vid("E"), vid(f"U3_{suf}"))
    i1 = op2("div", vid(f"U12_{suf}"), vid(f"X1_{suf}"))
    i2 = op2("div", vid(f"U12_{suf}"), vid(f"X2_{suf}"))

    for vname, expr in [(f"I3_{suf}", i3), (f"U3_{suf}", u3), (f"U12_{suf}", u12), (f"I1_{suf}", i1), (f"I2_{suf}", i2)]:
        sec += mth(20, y, dfn(vname, expr))
        sec += mth(240, y, evl(op1("absval", vid(vname))))
        sec += mth(390, y, evl(op2("div", fn1("arg", vid(vname)), vid("deg"))))
        y += 32
    y += 10

    sec += txt(20, y, "Проверка по законам Кирхгофа и баланс мощностей:")
    y += 28
    kcl = op2("minus", vid(f"I3_{suf}"), par(op2("plus", vid(f"I1_{suf}"), vid(f"I2_{suf}"))))
    kvl1 = op2("minus", op2("plus", mult(vid(f"I3_{suf}"), vid(f"X3_{suf}")), mult(vid(f"I1_{suf}"), vid(f"X1_{suf}"))), vid("E"))
    kvl2 = op2("minus", mult(vid(f"I1_{suf}"), vid(f"X1_{suf}")), mult(vid(f"I2_{suf}"), vid(f"X2_{suf}")))

    for kname, kexpr in [(f"KCL_{suf}", kcl), (f"KVL1_{suf}", kvl1), (f"KVL2_{suf}", kvl2)]:
        sec += mth(20, y, dfn(kname, kexpr))
        sec += mth(290, y, evl(vid(kname)))
        y += 28
    y += 10

    s_ist = mult(vid("E"), op1("conjugate", vid(f"I3_{suf}")))
    s_potr = plus(
        mult(op2("pow", op1("absval", vid(f"I1_{suf}")), num(2)), vid(f"X1_{suf}")),
        mult(op2("pow", op1("absval", vid(f"I2_{suf}")), num(2)), vid(f"X2_{suf}")),
        mult(op2("pow", op1("absval", vid(f"I3_{suf}")), num(2)), vid(f"X3_{suf}"))
    )
    sec += mth(20, y, dfn(f"Sист_{suf}", s_ist))
    sec += mth(290, y, dfn(f"Sпотр_{suf}", s_potr))
    y += 28
    sec += mth(20, y, evl(vid(f"Sист_{suf}")))
    sec += mth(290, y, evl(vid(f"Sпотр_{suf}")))
    y += 30

    sec += mth(20, y, dfn(f"Pист_{suf}", fn1("Re", vid(f"Sист_{suf}"))))
    sec += mth(290, y, dfn(f"Pпотр_{suf}", fn1("Re", vid(f"Sпотр_{suf}"))))
    y += 28
    sec += mth(20, y, evl(vid(f"Pист_{suf}")))
    sec += mth(290, y, evl(vid(f"Pпотр_{suf}")))
    y += 30

    sec += mth(20, y, dfn(f"Qист_{suf}", fn1("Im", vid(f"Sист_{suf}"))))
    sec += mth(290, y, dfn(f"Qпотр_{suf}", fn1("Im", vid(f"Sпотр_{suf}"))))
    y += 28
    sec += mth(20, y, evl(vid(f"Qист_{suf}")))
    sec += mth(290, y, evl(vid(f"Qпотр_{suf}")))
    y += 40
    return sec

body += add_calc_block("6. Расчёт при первой резонансной частоте f0_1:", "f0_1", "1")
body += add_calc_block("7. Расчёт при второй резонансной частоте f0_2:", "f0_2", "2")

footer = f"\t{lt}/regions{gt}\n{lt}/worksheet{gt}"

with open(file_path, "w", encoding="utf-8") as f:
    f.write(clean_head + reg_open + "\n" + body + footer)

print("Готово! Файл 13_вар_ЛР3.xmcd собран с чистой шапкой.")
