import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelWithHarden
]
class TestFunctionalityIPV6TunnelWithHarden(SystemVxoaIPV6Temp, TestCase):
    """
    VXOA-40067: Functionality of IPv6 Tunnels with harden
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.tunnel_mode = "ipsec"
        self.is_ipv4_traffic = False
        self.is_ipv6_traffic = True
        self.wanemsessions = [createWanemCliSession(0)]

    def after(self):
        self.spsessions[0].execute("interface wan0 security-mode 1")
        self.spsessions[0].execute("interface wan0:1 security-mode 1")

        self.step.genStep('Verify traffic from tga to wanem terminated')
        self.tgs[0]['tgsess'].execute('nohup ping6 %s -c 10 > /tmp/ping6.log &' % self.tb_para["WANEM_DPIP1V6"].lower())
        time.sleep(20)
        output = self.tgs[0]['tgsess'].execute('cat /tmp/ping6.log')
        self.step.genInfo(output)
        assert_true("100% packet loss" in output)

        self.step.genStep('Verify traffic from wanem to tga terminated')
        self.wanemsessions[0].execute('nohup ping6 %s -c 10 > /tmp/ping6.log &' % self.tb_para["TG1_DPIPV6"].lower())
        time.sleep(20)
        output = self.wanemsessions[0].execute('cat /tmp/ping6.log')
        self.step.genInfo(output)
        assert_true("100% packet loss" in output)

        self.spsessions[0].execute("interface wan0 security-mode 0")
        self.spsessions[0].execute("interface wan0:1 security-mode 0")
        
    def test_FunctionalityIPV6TunnelWithHarden(self):
        self.systemVxoaIPV6Temp()



