import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelOnRoute
]
class TestFunctionalityIPV6TunnelOnRoute(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-28747: Functionality of IPv6 Tunnels in Router Mode
    author: ytan
    """
    def init_sps(self):
        self.spa = 'b'
        self.spb = 'a'

    def init(self):
        self.wanIPs = [[self.tb_para["SP2_APPIPV6"].lower(), self.tb_para["SP1_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG2_DPIPV6"].lower(), self.tb_para["TG1_DPIPV6"].lower()]]

    
    def before(self):
        self.tgs = [self.tgs_info[1], self.tgs_info[0]]
        
    def test_FunctionalityIPV6TunnelOnRoute(self):
        self.systemVxoaIPV6Temp()



