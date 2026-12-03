import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelOnBridge
]
class TestFunctionalityIPV6TunnelOnBridge(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-28702: Functionality of IPv6 Tunnels in PBR Mode
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]

    
    def before(self):
        pass
        
    def test_FunctionalityIPV6TunnelOnBridge(self):
        self.systemVxoaIPV6Temp()



