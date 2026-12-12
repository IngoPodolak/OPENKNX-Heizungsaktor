import pcbnew, sys
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
for i in range(b.GetAreaCount()):
    b.GetArea(i).SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
for pd in b.GetPads():
    if pd.GetNetname() == 'GND' and pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        pd.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
f = pcbnew.ZONE_FILLER(b)
f.Fill(b.Zones())
b.Save(p)
print('filled')
