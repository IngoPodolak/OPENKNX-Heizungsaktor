import pcbnew, sys, re, collections
b = pcbnew.LoadBoard(sys.argv[1])
rep = sys.argv[2]
pcbnew.WriteDRCReport(b, rep, pcbnew.EDA_UNITS_MILLIMETRES, True)
txt = open(rep).read()
items = re.findall(r'\[(\w+)\]: ([^\n]*)\n([^\[]*)', txt)
cnt = collections.Counter(i[0] for i in items)
print(cnt)
