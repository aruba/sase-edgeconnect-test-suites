import pytest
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
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_TE1020,
    pytest.mark.networking_pppoe_ha,
    pytest.mark.test_03_Cfd_TE_1020_Configure_pppoe_in_ha_both_primary_and_secondary
]
class Test03CfdTE1020ConfigurePPPoEinHABothPrimaryAndSecondary(SystemVxoaHaPppoeTemp, TestCase):
    """
    TE-1020
    Configure PPPoE on Edge-HA both primary and secondary and verify route policy is configured as drop when PPP0 does not have IP.

    Steps:
    1)Edge HA & VRRP is configured on the appliances ecva1 & ecva2.
    2)Configure PPPoE in VR5, VR6.
    3)Configure PPPoE in the appliance ecva1(primary) and ecva2(Secondary) on wan1 interfaces.
    4)Verify PPPOE using cli "show interface virtual".
    5)Verify PPPoE from interface,route & deployment pages.
    6)Verify route-policy is created for edge-HA INET1, INET2 in appliance ecva1 & ecva2.
    7)Bring down the gig1 interface in VR5 and verify route policy is configured to drop in ecva1.
    8)Bring down the gig1 interface in VR6 and verify route policy is configured to drop in ecva2.
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.org_dep_data1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp1_ne)
        self.org_dep_data2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp2_ne)
        self.vrrp_priority = [120, 150]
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

    def test_03_Cfd_TE_1020_Configure_pppoe_in_ha_both_primary_and_secondary(self):
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        configVRPPPoE(self.vrs[1]['vr_sess'], self.pppoe_config_2[0], self.pppoe_auth)
        self.ConfigurePPOEinSP(self.sp1_ne, username="admin", pwd=lab_credentials.get('lab_password'), interface="wan1")
        self.ConfigurePPOEinSP(self.sp2_ne, username="admin", pwd=lab_credentials.get('lab_password'), interface="wan1")
        self.update_deployment_with_pppoe(self.sp1_ne, interface="wan1")
        self.update_deployment_with_pppoe(self.sp2_ne, interface="wan1")
        time.sleep(30)
        self.verifyPPPoE_virtual(self.sp1)
        self.verifyPPPoE_virtual(self.sp2)
        self.verify_ppp_in_intf_page(self.sp1_ne)
        self.verify_ppp_in_intf_page(self.sp2_ne)
        self.verify_ppp_in_route_page(self.sps[0])
        self.verify_ppp_in_route_page(self.sps[1])
        self.verify_ppp_deploy_page(self.sp1_ne)
        self.verify_ppp_deploy_page(self.sp2_ne)
        self.VerifyRoutePolicyForHA(self.sp1, self.sp1_ne, label=self.wan_labels[0])
        self.VerifyRoutePolicyForHA(self.sp2, self.sp2_ne, label=self.wan_labels[1])
        self.ConfigVRInterfaceFlap(self.vrs[0]['vr_sess'], 1, "shutdown")
        time.sleep(60)
        self.VerifyRoutePolicyForHA(self.sp1, self.sp1_ne, HA_drop=True)
        self.step.genStep("Change VRRP priority of appliance ecva2 to make master")
        self.configVRRPByRest(self.sp_name, self.vrrp_cfg)
        time.sleep(180)
        self.ConfigVRInterfaceFlap(self.vrs[1]['vr_sess'], 1, "shutdown")
        time.sleep(60)
        self.VerifyRoutePolicyForHA(self.sp2, self.sp2_ne, label=self.wan_labels[1], HA_drop=True)

    def tearDown(self):
        self.configVRRP()
        response1 = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp1_ne, self.org_dep_data1)
        self.step.genInfo("Post Response: {}".format(response1))
        response2 = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp2_ne, self.org_dep_data2)
        self.step.genInfo("Post Response: {}".format(response2))
        self.ConfigVRInterfaceFlap(self.vrs[0]['vr_sess'], 1)
        self.ConfigVRInterfaceFlap(self.vrs[1]['vr_sess'], 1)
        self.step.genInfo("Remove pppoe in appliances and VR5,VR6")
        self.ConfigurePPOEinSP(self.sp1_ne, configure=False)
        self.ConfigurePPOEinSP(self.sp2_ne, configure=False)
        self.uncofig_VR(self.vrs[0], self.sp1_wan1)
        self.uncofig_VR(self.vrs[0], self.sp2_wan1)

