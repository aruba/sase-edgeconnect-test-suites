import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy
from randmac import RandMac
import ipaddress
 
pytestmark = [
    pytest.mark.dhcp_cfd_TE1500,
    pytest.mark.test_zz_TE1500_vxoa_84267_teardown]

class TestDhcpcfdTE1500Teardown(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    TestTeardown for CFD TE-1500: VXOA-84267
    SPATMN-7900
 
    author: sselvarajan
    """

    def init(self):
        self.tg_names = self.get_tgs(self.tb_components)

    def test_zz_TE1500_vxoa_84267_teardown(self):
        """
        TestTeardown for TE1500-DHCP relay with VRRP:
            1)Remove overlays
            2)Delete VRRP configuration on sub interfacesfrom both appliances
            3)Restore the deployment to base configuration
        """

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.deleteVRRPByRest(self.sps)
    
    