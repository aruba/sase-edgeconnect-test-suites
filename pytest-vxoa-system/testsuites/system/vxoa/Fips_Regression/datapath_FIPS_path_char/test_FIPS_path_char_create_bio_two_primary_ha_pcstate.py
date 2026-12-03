import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF,
    pytest.mark.systemtest_vxoa_FIPS_Reg_path_char,
    pytest.mark.TestFIPSRegBioTwoPrimaryHaPathcharState,
    pytest.mark.skip()
]
class TestFIPSRegBioTwoPrimaryHaPathcharState(SystemVxoaFIPSPathCharTemp, TestCase):
    """
    VXOA-47269: When the tunnels are build verify that the Path TX state of sending and receiving appliance is Long Idle/Short Idle and Path Rx state is Idle (show int tunnel tunnel_1 pathchar-state)
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pri_ha"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))

    def systemVxoaPathCharTemp(self):
        #self.capture_packet(appliance_name="fips3a-ecxs", file=filename, interface="mgmt0")
        #self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager()
        self.configOverlay()
        #self.stop_capture_packet()
        self.step.genStep("Verify pathchar TX state is Long Idle, RX state is Idle")
        time.sleep(310)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Long Idle")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Long Idle")

    def test_FIPSRegBioTwoPrimaryHaPathcharState(self):
        #filename = os.path.splitext(os.path.basename(__file__))[0] + ".pcap"
        self.systemVxoaPathCharTemp()