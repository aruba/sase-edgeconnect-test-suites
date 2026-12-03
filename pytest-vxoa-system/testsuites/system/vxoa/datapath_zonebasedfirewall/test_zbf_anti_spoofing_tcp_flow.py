import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_anti_spoofing_tcp_flow,
    pytest.mark.skip()
]
class TestZbfAntiSpoofingTcpFlow(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44504: Test anti-spoofing with fragmented tcp traffic,
    by spoofing ip address of interface "X" subnet and sending to other interfaces of the box

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.protocol = 'tcp'

    def sendTraffic(self):
        self.step.genStep("Generate tcp flow with spoofing ip as source ip: src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup nmap -S %s -e eth1 -sS %s -p%s -PN &" % (self.src_ip, self.dst_ip, "1-100"))

    def abortTraffic(self):
        self.step.genStep("killall -9 nmap, reset flows.")
        self.src_sess.execute("killall -9 nmap")
        self.spb_session.execute("active-flows reset-all")
        time.sleep(3)

    def test_zbf_anti_spoofing_tcp_flow(self):
        self.systemVxoaZoneBasedFirewallAntiSpoofingTemp()
