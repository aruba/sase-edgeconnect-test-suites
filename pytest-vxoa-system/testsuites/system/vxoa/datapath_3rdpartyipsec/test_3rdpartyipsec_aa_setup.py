import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_aa_setup
]
class Test3rdPartyIpsecSetup(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    Setup for 3rd Party IPSec Test Cases.

    author: yizhang
    """
    def init(self):
        self.zs = zscalerTools()
        self.zs.login()
        #self.deleteVpnCredentialsFromZscaler()
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.gms_rest.pushLabels()

    def test_3rdpartyipsec_aa_setup(self):
        #self.addVpnCredentialsToZscaler()
        #self.addLocationsToZscaler()

        self.setInternalSubnets(self.internal_subnets)
        self.setService(self.service)

        self.applyOverlay()

        self.disableEnforceOverlay()

        self.addLabels()
        
        # Already invoked in setUp method
        #self.configVRRP()

    def tearDown(self):
        self.zs.activateConfigurationChanges()
        self.zs.logout()
