import os

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "13_вар.xmcd")

with open(file_path, "r", encoding="utf-8") as f:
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
    global rid; rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="520" height="20" align-x="{x}" align-y="{y+15}"{gt}{lt}text{gt}{lt}p style="{st}"{gt}{s}{lt}/p{gt}{lt}/text{gt}{lt}/region{gt}\n'

def mth(x, y, xml):
    global rid; rid += 1
    return f'{lt}region region-id="{rid}" left="{x}" top="{y}" width="420" height="28" align-x="{x}" align-y="{y+15}"{gt}{lt}math{gt}{xml}{lt}/math{gt}{lt}/region{gt}\n'

def vid(name): return f'{lt}ml:id xml:space="preserve"{gt}{name}{lt}/ml:id{gt}'
def num(val): return f'{lt}ml:real{gt}{val}{lt}/ml:real{gt}'
def cpx(val): return f'{lt}ml:imag{gt}{val}{lt}/ml:imag{gt}'
def op2(op, a, b): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{b}{lt}/ml:apply{gt}'
def op1(op, a): return f'{lt}ml:apply{gt}{lt}ml:{op}/{gt}{a}{lt}/ml:apply{gt}'
def fn1(fname, a): return f'{lt}ml:apply{gt}{vid(fname)}{a}{lt}/ml:apply{gt}'
def plus(*args):
    res = args[0]
    for a in args[1:]: res = op2("plus", res, a)
    return res
def mult(*args):
    res = args[0]
    for a in args[1:]: res = op2("mult", res, a)
    return res
def dfn(name, expr): return f'{lt}ml:define{gt}{vid(name)}{expr}{lt}/ml:define{gt}'
def evl(expr): return f'{lt}ml:eval{gt}{expr}{lt}ml:result/{gt}{lt}/ml:eval{gt}'

body = txt(20, 20, "Лабораторная работа №2. Вариант 13", "Heading 1")
body += txt(20, 50, "1. Исходные данные:")

data = [
    ("w", num(314)),
    ("E2", mult(num(80), op2("pow", vid("e"), mult(cpx(1), num(90), vid("deg"))))),
    ("Ik", mult(num(10), op2("pow", vid("e"), mult(cpx(1), num(25), vid("deg"))))),
    ("R1", num(45)), ("R2", num(76)), ("R3", num(35)), ("R4", num(45)),
    ("R5", num(90)), ("R6", num(100)), ("R7", num(56)), ("R8", num(100)),
    ("L5", num(0.32)), ("L6", num(0.242)), ("L8", num(0.32)),
    ("C2", mult(num(20), op2("pow", num(10), op1("neg", num(6))))),
    ("C4", mult(num(50), op2("pow", num(10), op1("neg", num(6)))))
]

y = 80
for name, expr in data:
    body += mth(20, y, dfn(name, expr))
    y += 30

body += txt(20, y + 10, "2. Комплексные сопротивления ветвей:")
y += 40

z_list = [
    ("Z1", vid("R1")),
    ("Z2", op2("minus", vid("R2"), mult(cpx(1), op2("div", num(1), mult(vid("w"), vid("C2")))))),
    ("Z3", vid("R3")),
    ("Z4", op2("minus", vid("R4"), mult(cpx(1), op2("div", num(1), mult(vid("w"), vid("C4")))))),
    ("Z5", op2("plus", vid("R5"), mult(cpx(1), vid("w"), vid("L5")))),
    ("Z6", op2("plus", vid("R6"), mult(cpx(1), vid("w"), vid("L6")))),
    ("Z7", vid("R7")),
    ("Z8", op2("plus", vid("R8"), mult(cpx(1), vid("w"), vid("L8"))))
]

for name, expr in z_list:
    body += mth(20, y, dfn(name, expr))
    y += 35

body += txt(20, y + 10, "3. Метод контурных токов (по схеме варианта 13):")
y += 40

body += mth(20, y, dfn("I44", vid("Ik")))
y += 30

z11 = plus(vid("Z1"), vid("Z4"), vid("Z6"), vid("Z7"))
z22 = plus(vid("Z1"), vid("Z2"), vid("Z3"), vid("Z8"))
z33 = plus(vid("Z3"), vid("Z4"), vid("Z5"))
z12 = op1("neg", vid("Z1"))
z13 = op1("neg", vid("Z4"))
z23 = op1("neg", vid("Z3"))

zm_xml = f'{lt}ml:matrix rows="3" cols="3"{gt}{z11}{z12}{z13}{z12}{z22}{z23}{z13}{z23}{z33}{lt}/ml:matrix{gt}'
em_xml = f'{lt}ml:matrix rows="3" cols="1"{gt}{mult(vid("I44"), vid("Z7"))}{op1("neg", vid("E2"))}{num(0)}{lt}/ml:matrix{gt}'

body += mth(20, y, dfn("Zm", zm_xml))
y += 85
body += mth(20, y, dfn("Em", em_xml))
y += 85

sol_xml = mult(op2("pow", vid("Zm"), op1("neg", num(1))), vid("Em"))
body += mth(20, y, dfn("Sol", sol_xml))
y += 35

for i, name in enumerate(["I11", "I22", "I33"]):
    body += mth(20, y, dfn(name, op2("indexer", vid("Sol"), num(i))))
    y += 28

body += txt(20, y + 10, "4. Токи в ветвях (комплекс, модуль, фаза в град.):")
y += 40

branches = [
    ("I1", op2("minus", vid("I22"), vid("I11"))),
    ("I2", op1("neg", vid("I22"))),
    ("I3", op2("minus", vid("I33"), vid("I22"))),
    ("I4", op2("minus", vid("I33"), vid("I11"))),
    ("I5", op1("neg", vid("I33"))),
    ("I6", op1("neg", vid("I11"))),
    ("I7", op2("minus", vid("I11"), vid("I44"))),
    ("I8", op1("neg", vid("I22")))
]

for name, expr in branches:
    body += mth(20, y, dfn(name, expr))
    body += mth(230, y, evl(op1("absval", vid(name))))
    body += mth(370, y, evl(op2("div", fn1("arg", vid(name)), vid("deg"))))
    y += 30

body += txt(20, y + 10, "5. Напряжения на ветвях и источнике тока:")
y += 40

volts = [
    ("U1", mult(vid("I1"), vid("Z1"))),
    ("U2", op2("minus", mult(vid("I2"), vid("Z2")), vid("E2"))),
    ("U3", mult(vid("I3"), vid("Z3"))),
    ("U4", mult(vid("I4"), vid("Z4"))),
    ("U5", mult(vid("I5"), vid("Z5"))),
    ("U6", mult(vid("I6"), vid("Z6"))),
    ("U7", mult(vid("I7"), vid("Z7"))),
    ("U8", mult(vid("I8"), vid("Z8"))),
    ("Uk", op1("neg", vid("U7")))
]

for name, expr in volts:
    body += mth(20, y, dfn(name, expr))
    body += mth(240, y, evl(op1("absval", vid(name))))
    y += 28

body += txt(20, y + 10, "6. Активная (P), реактивная (Q) и полная (S) мощности ветвей:")
y += 40

for k in range(1, 9):
    sk_expr = mult(op2("pow", op1("absval", vid(f"I{k}")), num(2)), vid(f"Z{k}"))
    body += mth(20, y, dfn(f"S{k}", sk_expr))
    body += mth(210, y, dfn(f"P{k}", fn1("Re", vid(f"S{k}"))))
    body += mth(350, y, dfn(f"Q{k}", fn1("Im", vid(f"S{k}"))))
    y += 28
    body += mth(210, y, evl(vid(f"P{k}")))
    body += mth(350, y, evl(vid(f"Q{k}")))
    y += 30

body += txt(20, y + 10, "7. Баланс активных, реактивных и полных мощностей:")
y += 40

s_ist = op2("plus", mult(vid("E2"), op1("conjugate", vid("I2"))), mult(vid("Uk"), op1("conjugate", vid("Ik"))))
s_potr = plus(*[vid(f"S{k}") for k in range(1, 9)])

body += mth(20, y, dfn("S_ist", s_ist))
y += 30
body += mth(20, y, dfn("S_potr", s_potr))
y += 35

body += mth(20, y, evl(vid("S_ist")))
body += mth(280, y, evl(vid("S_potr")))
y += 35

body += mth(20, y, dfn("P_ist", fn1("Re", vid("S_ist"))))
body += mth(280, y, dfn("P_potr", fn1("Re", vid("S_potr"))))
y += 28
body += mth(20, y, evl(vid("P_ist")))
body += mth(280, y, evl(vid("P_potr")))
y += 35

body += mth(20, y, dfn("Q_ist", fn1("Im", vid("S_ist"))))
body += mth(280, y, dfn("Q_potr", fn1("Im", vid("S_potr"))))
y += 28
body += mth(20, y, evl(vid("Q_ist")))
body += mth(280, y, evl(vid("Q_potr")))

footer = f"\t{lt}/regions{gt}\n{lt}/worksheet{gt}"

with open(file_path, "w", encoding="utf-8") as f:
    f.write(clean_head + reg_open + "\n" + body + footer)

print("Готово! В файл 13_вар.xmcd добавлены активная и реактивная мощности.")
