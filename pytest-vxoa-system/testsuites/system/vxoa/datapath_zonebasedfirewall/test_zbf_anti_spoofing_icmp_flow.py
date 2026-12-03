import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_anti_spoofing_icmp_flow,
    pytest.mark.skip()
]
class TestZbfAntiSpoofingIcmpFlow(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44521: Test anti-spoofing with fragmented icmp traffic,
    by spoofing ip address of interface "X" subnet and sending to other interfaces of the box

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.protocol = 'icmp'

    def sendTraffic(self):
        self.step.genStep("Generate icmp flow with spoofing ip as source ip: src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup nmap -S %s -e eth1 -PE %s &" % (self.src_ip, self.dst_ip))

    def abortTraffic(self):
        self.step.genStep("killall -9 nmap, reset flows.")
        self.src_sess.execute("killall -9 nmap")
        self.spb_session.execute("active-flows reset-all")
        time.sleep(3)

    def test_zbf_anti_spoofing_icmp_flow(self):
        self.systemVxoaZoneBasedFirewallAntiSpoofingTemp()
