import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelOnSubInterface
]
class TestFunctionalityIPV6TunnelOnSubInterface(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-28758: Functionality of IPv6 Tunnels on Sub Interfaces
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[(lab_credentials.get('ip6_0840')), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]

    
    def before(self):
        self.spsessions[0].execute(("interface bvi0:2 ip address " + lab_credentials.get('ip6_0840') + " /64 nexthop " + lab_credentials.get('ip6_0838')))
        self.spsessions[0].execute("interface bvi0:2 outbound-max-bw 4000")
        self.spsessions[0].execute("wr m")

    def tearDown_Case(self):
        self.spsessions[0].execute("no interface bvi0:2")
        self.spsessions[0].execute("wr m")
        self.reboot()
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        
    def test_FunctionalityIPV6TunnelOnSubInterface(self):
        self.systemVxoaIPV6Temp()



