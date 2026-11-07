from routing import selected_route
from backend_0 import configured_value_0
from backend_1 import configured_value_1
from backend_2 import configured_value_2
from backend_3 import configured_value_3

def required_value():
    route = selected_route()
    if route == 0:
        return configured_value_0()
    if route == 1:
        return configured_value_1()
    if route == 2:
        return configured_value_2()
    return configured_value_3()
