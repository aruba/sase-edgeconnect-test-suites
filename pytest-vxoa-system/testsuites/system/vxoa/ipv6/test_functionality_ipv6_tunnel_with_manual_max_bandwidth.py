import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelWithManualMaxBandwidth
]
class TestFunctionalityIPV6TunnelWithManualMaxBandwidth(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-29662: Functionality of IPv6 Tunnels with Manual Max Bandwidth
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.manual_max_bandwidth = 2000

    def before(self):
        pass
        
    def test_FunctionalityIPV6TunnelWithManualMaxBandwidth(self):
        self.systemVxoaIPV6Temp()



