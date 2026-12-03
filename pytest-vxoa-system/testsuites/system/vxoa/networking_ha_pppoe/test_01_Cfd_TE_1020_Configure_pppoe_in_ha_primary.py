import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_TE1020,
    pytest.mark.networking_pppoe_ha,
    pytest.mark.test_01_Cfd_TE_1020_Configure_pppoe_in_ha_primary
]
class Test01CfdTE1020ConfigurePPPoEinHaPrimary(SystemVxoaHaPppoeTemp, TestCase):
    """
    TE-1020
    Configure PPPoE on Edge-HA primary and verify route policy is configured as drop when PPP0 does not have IP.

    Steps:
    1)Edge HA & VRRP is configured on the appliances ecva1 & ecva2.
    2)Configure PPPoE in VR5.
    3)Configure PPPoE in the appliance ecva1(primary) on wan1 interface.
    4)Configure INET1 as PPPoE on deployment page on the appliance ecva1.
    5)Verify PPPOE using cli "show interface virtual".
    6)Verify PPPoE from interface,route & deployment pages.
    7)Verify route-policy is created for edge-HA INET1.
    8)Bring down the gig1 interface in VR5.
    9)Verify route policy for INET1-for HA is configured as "drop"
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.org_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp1_ne)

    def test_01_Cfd_TE_1020_Configure_pppoe_in_ha_primary(self):
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        self.ConfigurePPOEinSP(self.sp1_ne, username="admin", pwd=lab_credentials.get('lab_password'), interface="wan1")
        self.update_deployment_with_pppoe(self.sp1_ne, interface="wan1")
        time.sleep(30)
        self.verifyPPPoE_virtual(self.sp1)
        self.verify_ppp_in_intf_page(self.sp1_ne)
        self.verify_ppp_in_route_page(self.sps[0])
        self.verify_ppp_deploy_page(self.sp1_ne)
        self.VerifyRoutePolicyForHA(self.sp1, self.sp1_ne)
        self.ConfigVRInterfaceFlap(self.vrs[0]['vr_sess'], 1, "shutdown")
        time.sleep(60)
        self.VerifyRoutePolicyForHA(self.sp1, self.sp1_ne, HA_drop=True)

    def tearDown(self):
        response = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp1_ne, self.org_dep_data)
        self.step.genInfo("Post Response: {}".format(response))
        self.ConfigVRInterfaceFlap(self.vrs[0]['vr_sess'], 1)
        self.step.genInfo("Remove pppoe in appliance and VR5")
        self.ConfigurePPOEinSP(self.sp1_ne, configure=False)
        self.uncofig_VR(self.vrs[0], self.sp1_wan1)

