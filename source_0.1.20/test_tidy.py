"""Checks the tidy-up: what is hidden, that nothing hidden is needed by a furnished building's shop, and the door sign's choice. Argument: mod folder."""
import sys, re, os, lupa; mod = sys.argv[1]; rd = lambda p: open(f"{mod}/{p}", encoding="utf-8").read()
md = rd("modDesc.xml"); items = re.findall(r'<storeItem xmlFilename="xml/(\w+)\.xml"', md); assert len(items) == len(set(items))
shown = [k for k in items if "<showInStore>true<" in rd(f"xml/{k}.xml")]; hidden = [k for k in items if k not in shown]; print("items", len(items), "shown", len(shown), "hidden", len(hidden)); print("SHOWN", *[re.search("<name>(.*?)<", rd(f"xml/{k}.xml")).group(1) + ";" for k in shown])
for k in items:
    for q in re.findall(r'<item filename="xml/(\w+)\.xml"', rd(f"xml/{k}.xml")): assert q in shown, (k, q)
L = lupa.LuaRuntime(); L.execute("XMLValueType={} PlaceableConfigurationItem={} types={} g_placeableConfigurationManager={addConfigurationType=function(_,n,t,x,c) assert(c==PlaceableConfigurationItem) types[n]=t end} vis={} function setVisibility(n,v) vis[n]=v end")
L.execute(rd("scripts/PlaceableOfficeSign.lua")); L.execute("PlaceableOfficeSign.initSpecialization() assert(types.officeWording)")
nodes = re.findall(r'<plate node="(\w+)"', rd("xml/doorSign.xml")); names = re.findall(r'<officeWordingConfiguration name="([^"]+)" saveId="officeWording(\w+)"', rd("xml/doorSign.xml")); assert ["plate" + b for _, b in names] == nodes and len(nodes) == 5
L.globals().nodes = L.table(*nodes)
for i in range(1, 6):
    L.execute(f"p={{configurations={{officeWording={i}}},xmlFile={{iterate=function(_,k,f) for i=1,#nodes do f(i,i) end end,getValue=function(_,k) return nodes[tonumber(k:match('%d+'))] end}}}} PlaceableOfficeSign.onLoad(p)")
    assert [n for n in nodes if L.eval(f"vis.{n}")] == [nodes[i - 1]]
print("door sign ok")
