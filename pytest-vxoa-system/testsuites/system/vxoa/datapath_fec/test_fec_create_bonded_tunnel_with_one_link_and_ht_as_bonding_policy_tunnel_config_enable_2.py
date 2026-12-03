import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_tunnel_config_enable_2
]
class TestCreateBondedTunnelWithOneLinkAndHtAsBondingPolicyTunnelConfigEnable2(SystemVxoaFECTemp,TestCase):
    """
    VXOA-: Change tunnel settings FEC to enable, FEC Ratio to 1:2, should not affect FEC ratio
    negative test case, support gms 8.4+
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "0 0 0.5"
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto', 'no', '1:5']
        else:
            self.tunnel_config = ['enable', 'no', '1:5']

    def configTunnelSetting(self):
        self.step.genStep("Config fec and fec ratio on tunnel setting: enable, 1:2")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        data['selectedFec'] = 'enable'
        data['fecMaxRatio'] = '2'
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)

    def test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_tunnel_config_enable_2(self):
        self.systemVxoaTunnelConfigFECTemp(after=['auto', 'yes', '1:5'])
