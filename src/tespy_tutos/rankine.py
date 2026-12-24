from tespy.networks import Network
from tespy.components import(
    SimpleHeatExchanger,Compressor,Valve,CycleCloser
)
from tespy.connections import Connection

my_plant=Network()

my_plant.units.set_defaults(
    temperature="degC",pressure="bar",enthalpy="kJ/kg",heat="MW", power="MW"
)

#composants for the circuit
"""
Note that for the system the condensor is a heat sink because all heat is carry into it
And so the evaporator is a heat source because all the heat is carry from the evaporator.
"""
cc=CycleCloser("cycle closer")
#heat sink
co=SimpleHeatExchanger("condenseur")
# heat source
ev=SimpleHeatExchanger("evaporator")
cp=Compressor("compressor")
va=Valve("valve")


# connections for the circuit
c1=Connection(cc,"out1",ev,"in1",label="1")
c2=Connection(ev,"out1",cp,"in1",label="2")
c3=Connection(cp,"out1",co,"in1",label="3")
c4=Connection(co,"out1",va,"in1",label="4")
c0=Connection(va,"out1",cc,"in1",label="0")

my_plant.add_conns(c1,c2,c3,c4,c0)

# parameters of circuits
cp.set_attr(eta_s=.8)
co.set_attr(pr=.98,Q=-1000)
ev.set_attr(pr=.98)

c2.set_attr(T=20,x=1,fluid={"water":1})
c4.set_attr(T=80,x=0)

my_plant.solve(mode="design")
my_plant.print_results()
print(f"COP = {abs(co.Q.val)/cp.P.val}")
