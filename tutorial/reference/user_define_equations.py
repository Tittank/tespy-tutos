from tespy.tools import UserDefinedEquation

def geoetric_mean(ude):
    """0=T_evaporation - sqrt(T_source*T_sink)"""
    source, evaporator,sink=ude.conns
    return evaporator.calc_T()-(source.calc_T()*sink.calc_T())**.5

def dependents(ude):
    """Return a list of variables, the equation depends on"""
    source, evaporator,sink=ude.conns
    return[
        source.p,source.h, evaporator.p, evaporator.h, sink.p, sink.h,
    ]







