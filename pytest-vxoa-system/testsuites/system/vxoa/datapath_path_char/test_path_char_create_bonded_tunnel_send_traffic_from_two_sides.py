import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_send_traffic_from_two_sides
]
class TestBondedTunnelSendTraffic2Sides(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45938: Create a bonded tunnel with two primary links,send traffic from two sides, verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "sendfrom2sides"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTrafficFromtga()
        time.sleep(3)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(spsession=self.spsessions[0], txstate="Send", rxstate="Receive")
        self.sendIperfTrafficFromtgb()
        time.sleep(3)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[1], pathState="Active")
        else:
            self.verifyPathchar(spsession=self.spsessions[1], txstate="Send", rxstate="Receive")
        self.step.genStep('2.Verify pathchar after 1min, TX state is Short Idle,RX state is Idle')
        self.__abortSendTrafficsByIperf()
        time.sleep(65)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Short Idle")
            self.verifyPathcharState(self.spsessions[1], pathState="Short Idle")
        else:
            self.verifyPathchar(spsession=self.spsessions[0], txstate='Short Idle', rxstate="Idle")
            self.verifyPathchar(spsession=self.spsessions[1], txstate='Short Idle', rxstate="Idle")
        self.step.genStep('3.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
        self.sendIperfTrafficFromtga()
        time.sleep(3)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
            self.verifyPathcharState(self.spsessions[1], pathState="Active")
        else:
            self.verifyPathchar(spsession=self.spsessions[0], txstate="Send", rxstate="Receive")
            self.verifyPathchar(spsession=self.spsessions[1], txstate="Send", rxstate="Receive")
        self.step.genStep('4.Verify pathchar after 6min TX state is Long Idle,RX state is Idle')
        self.__abortSendTrafficsByIperf()
        time.sleep(370)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Long Idle")
            self.verifyPathcharState(self.spsessions[1], pathState="Long Idle")
        else:
            self.verifyPathchar(spsession=self.spsessions[0], txstate='Long Idle', rxstate="Idle")
            self.verifyPathchar(spsession=self.spsessions[1], txstate='Long Idle', rxstate="Idle")
        self.step.genStep('5.Verify pathchar send traffic again, TX state is Short Idle,RX state is Idle')
        self.sendIperfTrafficFromtga()
        time.sleep(3)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
            self.verifyPathcharState(self.spsessions[1], pathState="Active")
        else:
            self.verifyPathchar(spsession=self.spsessions[0], txstate="Send", rxstate="Receive")
            self.verifyPathchar(spsession=self.spsessions[1], txstate="Send", rxstate="Receive")

    def sendIperfTrafficFromtga(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 200 -l 128K -p 2481 &' % self.tb_para['TG2_DPIP'])

    def sendIperfTrafficFromtgb(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tgb to tga.")
        self.tga['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tgb['tgsess'].execute('nohup iperf3 -c  %s -t 200 -l 128K -p 2481 &' % self.tb_para['TG1_DPIP'])

    def test_path_char_create_bonded_tunnel_send_traffic_from_two_sides(self):
        self.systemVxoaPathCharTemp()

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")