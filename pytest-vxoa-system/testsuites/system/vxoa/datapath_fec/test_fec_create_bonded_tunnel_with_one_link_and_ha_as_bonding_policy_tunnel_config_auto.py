import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_ha_as_bonding_policy_tunnel_config_auto
]
class TestCreateBondedTunnelWithOneLinkAndHaAsBondingPolicyTunnelConfigAuto(SystemVxoaFECTemp,TestCase):
    """
    VXOA-: Change tunnel settings FEC to auto, should not affect FEC ratio
    negative test case, support gms 8.4+
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "0 0 0.5"
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['yes', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'no', '1:5']

    def configTunnelSetting(self):
        self.step.genStep("Config fec and fec ratio on tunnel setting: auto")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        data['selectedFec'] = 'auto'
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)

    def test_fec_create_bonded_tunnel_with_one_link_and_ha_as_bonding_policy_tunnel_config_auto(self):
        self.systemVxoaTunnelConfigFECTemp(after=['yes', 'yes', '1:5'])
