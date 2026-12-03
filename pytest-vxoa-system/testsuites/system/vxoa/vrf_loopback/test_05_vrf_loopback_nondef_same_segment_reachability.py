import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_equal
from templates.vxoa.system_vxoa_vrf_loopback import *

pytestmark = [
    pytest.mark.vrf_loopback,
    pytest.mark.test_vrf_loopback_nondef_same_segment_reachability
]

class TestVrfLoopbackNondefaultSameegmentReachability(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56328 : Testcase to check vrf loopback rechability across nondef same segment
		Keywords:VRF,SDWAN,ZONE,Loopback
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackNondefaultSameSegmentReachability(self):

        self.init2()

        # ------------------------ Change VRF of LAN0 Interface on Deployment Page to BLACK VRF ON BOTH DEVICES

        self.step.genStep("Change VRF of LAN0 Interface on Deployment Page to Black VRF on both devices")

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Black'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Black'])

        time.sleep(40)

        # ------------------------Verify Reachability - BLACK to BLACK\

        time.sleep(120)

        self.step.genStep("Verify Reachability - BLACK to BLACK")

        self.verify_Reachability(self.loopback_ip_map['lo18'], self.tgs[0], self.tgs[1], self.spsession,
                                 self.spsession_other, vrf1='Black', vrf2='Black')


        # ---------------------SHUT/NO SHUT of LOOPBACK INTERFACE

        self.spsession.execute("interface lo18 shutdown")

        self.spsession.execute("no interface lo18 shutdown")

        time.sleep(40)

        self.verify_Reachability(self.loopback_ip_map['lo18'], self.tgs[0], self.tgs[1], self.spsession,
                                 self.spsession_other, vrf1='Black', vrf2='Black')

        # ------------------------ Change VRF of LAN0 Interface on Deployment Page to RED VRF

        self.step.genStep("Change VRF of LAN0 Interface on Deployment Page to Red VRF on both devices")

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Red'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Red'])

        time.sleep(40)

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Red'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Red'])

        # ------------------------Verify Reachability - RED to RED

        time.sleep(120)

        self.step.genStep("Verify Reachability - RED to RED")

        self.verify_Reachability(self.loopback_ip_map['lo13'], self.tgs[0], self.tgs[1], self.spsession, self.spsession_other,vrf1='Red',vrf2='Red')

















































































































