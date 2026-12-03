import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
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
    pytest.mark.test_02_Cfd_TE_1020_Configure_pppoe_in_ha_secondary
]
class Test02CfdTE1020ConfigurePPPoEinHaSecondary(SystemVxoaHaPppoeTemp, TestCase):
    """
    TE-1020
    Configure PPPoE on Edge-HA secondary and verify route policy is configured as drop when PPP0 does not have IP.

    Steps:
    1)Edge HA & VRRP is configured on the appliances ecva1 & ecva2.
    2)Configure PPPoE in VR5.
    3)Configure PPPoE in the appliance ecva2(Secondary) on wan1 interface.
    4)Configure INET2 as PPPoE on deployment page on the appliance ecva2.
    5)Verify PPPOE using cli "show interface virtual".
    6)Verify PPPoE from interface,route & deployment pages.
    7)Verify route-policy is created for edge-HA INET2.
    8)Bring down the gig1 interface in VR5.
    9)Verify route policy for INET2-for HA is configured as "drop"
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.vrrp_priority = [130, 140]
        self.org_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp2_ne)
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 50,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1655')),
                    "adv_timer": 1,
                    "priority": self.vrrp_priority[0],
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva1_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 50,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1655')),
                    "adv_timer": 1,
                    "priority": self.vrrp_priority[1],
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva2_vrrp_by_default"
                }
            }
        }

    def test_02_Cfd_TE_1020_Configure_pppoe_in_ha_secondary(self):
        configVRPPPoE(self.vrs[1]['vr_sess'], self.pppoe_config_2[0], self.pppoe_auth)
        self.ConfigurePPOEinSP(self.sp2_ne, username="admin", pwd=lab_credentials.get('lab_password'), interface="wan1")
        self.update_deployment_with_pppoe(self.sp2_ne, interface="wan1")
        time.sleep(30)
        self.verifyPPPoE_virtual(self.sp2)
        self.verify_ppp_in_intf_page(self.sp2_ne)
        self.verify_ppp_in_route_page(self.sps[1])
        self.verify_ppp_deploy_page(self.sp2_ne)
        self.VerifyRoutePolicyForHA(self.sp2, self.sp2_ne, label=self.wan_labels[1])
        self.step.genStep("Change VRRP priority of appliance ecva2 to make master")
        self.configVRRPByRest(self.sp_name, self.vrrp_cfg)
        time.sleep(180)
        self.ConfigVRInterfaceFlap(self.vrs[1]['vr_sess'], 1, "shutdown")
        time.sleep(60)
        self.VerifyRoutePolicyForHA(self.sp2, self.sp2_ne, label=self.wan_labels[1], HA_drop=True)

    def tearDown(self):
        self.configVRRP()
        response = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp2_ne, self.org_dep_data)
        self.step.genInfo("Post Response: {}".format(response))
        self.ConfigVRInterfaceFlap(self.vrs[1]['vr_sess'], 1)
        self.step.genInfo("Remove pppoe in appliance and VR5")
        self.ConfigurePPOEinSP(self.sp2_ne, configure=False)
        self.uncofig_VR(self.vrs[1], self.sp2_wan1)

