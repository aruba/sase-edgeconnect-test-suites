import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_000_setup
]
class Test_TC_000_Setup(SystemVxoaRouteFilterTemp, TestCase):
    """
    TC-000: Route Filter test cases Setup;
    author: jhuang
    """
    def init(self):
        # Initialize settings
        self.init_subnet_sharing = 1
        self.init_bgp = 1
        self.init_ospf = 1
        self.init_tunnel = 1
        self.init_teardown = 0

    def test_TC_000_Setup(self):
        self.systemVxoaRouteFilterTemp()
