import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zz_teardown
]
class Test3rdPartyIpsecTeardown(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    Teardown for 3rd Party IPSec Test Cases.

    author: yizhang
    """
    def init(self):
        self.zs = zscalerTools()
        self.zs.login()

    def test_3rdpartyipsec_zz_teardown(self):
        #self.deleteVpnCredentialsFromZscaler()
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()

    def tearDown(self):
        #self.zs.activateConfigurationChanges()
        self.zs.logout()
        self.setService([])
