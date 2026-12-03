import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_mtu_1200_fragment
]
class Test3rdPartyIpsecZscalerMTU1200Fragment(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42525: Leave 1200 MTU on WAN0; upload large file to dropbox over IPSec tunnel; verify kernal fragment the packets on WAN side (USE PCAP and look for ESP IP fragmented packets), and traffic works fine.

    author: yizhang
    """
    def init(self):
        self.mtu = 1200
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def before(self):
        self.step.genStep("Set interface wan0 MTU to %s." % self.mtu)
        self.spsessions[0].execute("interface wan0 mtu %s" % self.mtu)

    def sendLargeData(self):
        self.step.genStep("Send UDP flow with larget BW.")
        self.tg['tgsess'].execute(("nohup iperf -c " + lab_credentials.get('ip_0013') + " -b 1000M -u &"))

    def verifyMTUWithESPFragment(self):
        self.step.genStep("Capture ESP fragmented packets via tcpdump.")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup tcpdump -i wan0 host %s and host %s -vv|grep ESP > /tmp/tcpdump.log &" % (self.local_ip[0], self.remote_ip[0]))
        self.spsessions[0].execute("killall -9 tcpdump")
        response = self.spsessions[0].execute("cat /tmp/tcpdump.log")
        applianceShellToCli(self.spsessions[0])
        length = re.findall(r'length.*?(\d+)\)', response)
        self.step.genStep("Verify the ESP fragmented packets length is smaller than the MTU.")
        for l in length:
            assert_true(self.mtu * 0.99 < int(l) < self.mtu)

    def test_3rdpartyipsec_zscaler_mtu_1200_fragment(self):
        self.systemVxoa3rdPartyIpsecTemp()
        self.sendLargeData()
        self.verifyMTUWithESPFragment()

    def restore(self):
        self.spsessions[0].execute("interface wan0 mtu 1500")
