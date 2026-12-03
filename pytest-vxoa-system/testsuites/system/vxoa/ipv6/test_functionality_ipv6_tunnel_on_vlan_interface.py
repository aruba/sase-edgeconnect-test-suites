import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelOnVlanInterface
]
class TestFunctionalityIPV6TunnelOnVlanInterface(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-28773: Functionality of IPv6 Tunnels on VLAN Interface
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[(lab_credentials.get('ip6_0842')), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.vlan_id = 100

    def before(self):
        self.spsessions[0].execute(("interface bvi0.%d ip address " + lab_credentials.get('ip6_0842') + " /64 nexthop " + lab_credentials.get('ip6_0841')) % self.vlan_id)
        self.spsessions[0].execute("interface bvi0.%d outbound-max-bw 4000" % self.vlan_id)
        self.spsessions[0].execute("wr m")
        self.tgs[0]['tgsess'].execute('ifup eth1.100')

    def tearDown_Case(self):
        self.spsessions[0].execute("no interface bvi0.%d" % self.vlan_id)
        self.spsessions[0].execute("wr m")
        self.tgs[0]['tgsess'].execute('ifdown eth1.100')

    def test_FunctionalityIPV6TunnelOnVlanInterface(self):
        self.systemVxoaIPV6Temp()



