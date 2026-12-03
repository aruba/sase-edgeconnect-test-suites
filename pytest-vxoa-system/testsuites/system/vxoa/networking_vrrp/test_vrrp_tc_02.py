import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_VRRP_TC_02
]
class Test_VRRP_TC_02(SystemVxoaVRRPTemp, TestCase):
    """
    VXOA-50850: vrrp_02: Verify VRRP configuration from GMS to the Appliance, modification and un-configuration is successful;
    author: jhuang
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'gms'

    def verifyTestScenarios(self):
        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRPByRest(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.step.genStep('Verify VRRP configurations are retained after save and reboot.')
        self.rebootAppliance(0)
        self.rebootAppliance(1)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.configVRRP(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRP(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

    def test_VRRP_TC_02(self):
        self.systemVxoaVRRPTemp()
