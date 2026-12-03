import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF,
    pytest.mark.systemtest_vxoa_FIPS_Reg_path_char,
    pytest.mark.TestFIPSRegBioTwoPrimaryHaTcpTrafficPathcharState,
    pytest.mark.skip()
]
class TestFIPSRegBioTwoPrimaryHaTcpTrafficPathcharState(SystemVxoaFIPSPathCharTemp, TestCase):
    """
    VXOA-47270: Configure an overlay with two primary underlay tunnels.
    When bidirectional traffic is sent through the tunnels verify that the Path TX state of sending and receiving appliance is Send and Path RX state is Receive for all three tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pri_ha"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        #self.capture_packet(appliance_name="fips3a-ecxs", file=filename, interface="wan0")
        #self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager()
        self.configOverlay()
        self.step.genStep("Send tcp traffic, verify pathchar on appliance, TX state is Send, RX state is Receive")
        self.sendIperfTraffic()
        #self.stop_capture_packet()
        time.sleep(10)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send")

    def test_FIPSRegBioTwoPrimaryHaTcpTrafficPathcharState(self):
        #filename = os.path.splitext(os.path.basename(__file__))[0] + ".pcap"
        self.systemVxoaPathCharTemp()

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])
