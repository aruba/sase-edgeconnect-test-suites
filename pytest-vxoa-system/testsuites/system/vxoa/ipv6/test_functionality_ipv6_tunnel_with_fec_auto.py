import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelWithFECAuto
]
class TestFunctionalityIPV6TunnelWithFECAuto(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-30149: Functionality of IPv6 Tunnels with FEC Auto
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]

    def startFlowsTesting(self):
        for i in range(2):
            self.spsessions[i].execute("interface tunnel %s packet fec auto" % (self.tunnels[0][i]))
            self.spsessions[i].execute("show tunnel %s" % self.tunnels[0][i])

        super(TestFunctionalityIPV6TunnelWithFECAuto, self).startFlowsTesting()
        
    def test_FunctionalityIPV6TunnelWithFECAuto(self):
        self.systemVxoaIPV6Temp()



