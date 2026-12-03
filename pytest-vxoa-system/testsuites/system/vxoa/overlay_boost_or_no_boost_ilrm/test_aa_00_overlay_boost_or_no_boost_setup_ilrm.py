import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_overlay_boost_common_ilrm,
    pytest.mark.overlays_boosts_and_no_boost_mini_ilrm,
    pytest.mark.test_aa_00_overlay_boost_or_no_boost_setup_ilrm
]
class TestAa00OverlayBoostOrNoBoostSetup(SystemVxoaBoostAndNoBoostPerOverlayIlrmTemp, TestCase):
    """
    Setup base config for overlay boost in ILRM mode.
    VXOA-62346 Testcase to setup base config for overlay boost in ILRM mode. 
    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()
        self.gmsrest = GmsRest()
        self.disable_vrf()
        self.static_route_config_vr1 = ['conf t', 'ip route %s %s %s' % (
                 self.tb_para['tgb2-eth1'], self.mask_32bit, self.tb_para['ecva-lan1']), 'end']
        self.static_route_config_vr5 = ['conf t', 'ip route %s %s %s' % (
                 self.tb_para['tga2-eth1'], self.mask_32bit, self.tb_para['ecvb-lan1']), 'end']
        self.vrs = createSpecificVRInfo(vr_names=self.vr_names)

    def test_aa_00_overlay_boost_or_no_boost_setup_ilrm(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.set_label()
        for sp in self.sps:
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, vrfs, fwmodes and zones on interfaces

        self.create_static_route(self.sps[0], subnet=self.tb_para['tga2-eth1'] + "/32", nhop=self.tb_para['VR1-G1'])
        self.create_static_route(self.sps[1], subnet=self.tb_para['tgb2-eth1'] + "/32", nhop=self.tb_para['VR5-G1'])
        for sp in self.sps:
            self.add_redistribution_map(sp, "default_rtmap_to_subsh", map_type="subshare-out", prio="10", src_proto="local", action="permit") 
        self.enableSubnetSharing(sps=self.sps, add_local_lan=True, add_local_wan=True, rtmap_to_subshare="default_rtmap_to_subsh")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_config_vr1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=self.static_route_config_vr5)
 
        # Configure boost on appliances
        self.configureBoostLicenseUnderDeployment(boost=10000)

    def disable_vrf(self):
        self.step.genStep("Disabling VRF")
        vrf_data = {"enable": False}
        postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("VRF Disabled")
