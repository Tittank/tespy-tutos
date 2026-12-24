### step1: imports, Network and units
from tespy.networks import Network
from tespy.components import (
    Source, Sink,
    Pump,Turbine,
    MovingBoundaryHeatExchanger,
    CycleCloser,
    PowerSink,PowerBus,
    Motor,Generator
)

from tespy.connections import Connection, PowerConnection

import matplotlib.pyplot as plt

nw=Network()
nw.units.set_defaults(
    temperature="degC",pressure="bar",pressure_difference="bar",
    enthalpy="kJ/kg",mass_flow="kg/s",power="MW",heat="MW",
)

### Step2: Components setting

#working cycle
turbine=Turbine('turbine')
condensor=MovingBoundaryHeatExchanger('condensor')
pump=Pump('pump')
evaporator=MovingBoundaryHeatExchanger('evaporator')
cc=CycleCloser('cycle closer')

# where the fluids come and go
geothermal_source=Source('geothermal_source')
geothermal_sink=Sink('geothermal_sink')
air_source=Source('air_source')
air_sink=Sink('air_sink')

# the power train
generator=Generator("generator")
motor=Motor('motor')
power_bus=PowerBus('bus',num_in=1,num_out=2)
grid=PowerSink('grid')


### fluid connections
a1=Connection(geothermal_source,'out1',evaporator,'in1',label='a1')
a2=Connection(evaporator,'out1',geothermal_sink,'in1',label='a2')


b1=Connection(cc,'out1',turbine,'in1',label='b1')
b2=Connection(turbine,'out1',condensor,'in2',label='b2')
b3=Connection(condensor,'out2',pump,'in1',label='b3')
b4=Connection(pump,'out1',evaporator,'in2',label='b4')
b5=Connection(evaporator,'out2',cc,'in1',label='b5')

c1=Connection(air_source,'out1',condensor,'in1',label='c1')
c2=Connection(condensor,'out1',air_sink,'in1',label='c2')
nw.add_conns(a1,a2,b1,b2,b3,b4,b5,c1,c2)


### Step4: power connections

e1=PowerConnection(turbine,'power',generator,'power_in',label='e1')
e2=PowerConnection(generator,'power_out',power_bus,'power_in1',label='e2')
e3=PowerConnection(power_bus,'power_out1',motor,'power_in',label='e3')
e4=PowerConnection(motor,'power_out',pump,'power',label='e4')
e5=PowerConnection(power_bus,'power_out2',grid,'power',label='e5')

nw.add_conns(e1,e2,e3,e4,e5)

### Step5: parameters
"""
How does the parameters are they choosen for boundary conditions?
How do we know the numbers of boundary conditions to set in a circuit and in a branch?
How do we know the numbers of boundary conditions to set in a component and what is the relationship between the ones set to a component and the ones set in a branch?
"""

a1.set_attr(fluid={'water':1},T=40,p=10,m=100)

b1.set_attr(fluid={"R245fa":1},x=1,T=105)

b3.set_attr(td_bubble=5)

c1.set_attr(fluid={'water':1}, T=10,p=1)
c2.set_attr(T=20)

turbine.set_attr(eta_s=.8)
pump.set_attr(eta_s=.7)

generator.set_attr(eta=.98)
motor.set_attr(eta=.98)

condensor.set_attr(dp1=0,dp2=0)
evaporator.set_attr(dp1=0,dp2=0)

condensor.set_attr(td_pinch=5)
evaporator.set_attr(td_pinch=8)

evaporator.set_attr(design=["td_pinch"],offdesign=["UA"])

### Step6: solve
# design_state=nw.save(as_dict=True)

# a1.set_attr(m=80)
# nw.solve('offdesign',design_path=design_state)

import user_define_equations as us

b1.set_attr(T=None)
rule=us.UserDefinedEquation(
    "optimal evaporator temperature",
    us.geoetric_mean,
    us.dependents,
    conns=[a1,b1,b3],
)
nw.add_ude(rule)

nw.solve('design')
nw.print_results()
print(f'COP = {e1.E.val/abs(evaporator.Q.val)}')
