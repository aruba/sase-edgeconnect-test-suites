import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc26_selfgen_to_tg_blue_vrf_CFD_TE813
]
class TestTc26SelfgenBlueVrfCFDTE813(SystemVrfZoneDatapathTemp, TestCase):
    """
    Jira ID: VXOA-61445
    CFD TE813, VXOA-60446:
    Negative scenario, Testcase for Selfgen traffic to lan side TG with Non-default segment scenario when interface admin down
    Features: VRF, ZBF, Selfgen
    author: Daneswari
    """

    def init(self):
        self.interfaces_1 = [self.apply_vrf_interface1] #lan0
        self.zones = ["Default"]
        self.vrfs = [self.blue_segment]
        self.src_segment = self.vrfs[0]
        #self.dst_segment = self.vrfs[0]

    def test_tc26_selfgen_to_tg_blue_vrf_CFD_TE813(self):
        self.step.genStep("Verify Selfgen traffic with ping <dest_IP> -seg when lan0 interface is in blue segment and lan0 is down")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1, vrfs=self.vrfs, zones=[self.zones[0]])
        self.interfaceConfig(self.sp1, interface=self.apply_vrf_interface1, state=False)
        self.sp1session = ApplianceSession(self.sp1, ssh_private_key=None)
        self.step.genStep("Ping from appliance to tg with -seg option")
        ping_result = self.sp1session.execute('ping -seg '+ self.src_segment + ' ' + self.flow_dst_ip1 + ' -c 10')
        self.step.genStep("Ping result should fail with error message instead of sending packets via mgmt interface which is having lower metric due to lan interface down")
        #assert_true("ping: sendmsg: Invalid argument" in ping_result, "Ping should result in error msg in this case")
        assert_true("Invalid argument" in ping_result, "Ping should result in error msg in this case")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.interfaceConfig(self.sp1, interface=self.apply_vrf_interface1, state=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.sp1session.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)