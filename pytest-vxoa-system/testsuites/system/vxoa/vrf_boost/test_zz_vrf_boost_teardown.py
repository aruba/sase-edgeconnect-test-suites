import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_boost,
    pytest.mark.vrf_overlays_boosts_common,
    pytest.mark.vrf_overlays_boosts_and_no_boost_mini,
    pytest.mark.vrf_overlays_boosts_mini,
    pytest.mark.test_zz_vrf_boost_teardown
]
class TestZzVrfBoostTeardown(SystemVxoaVrfBoostPerOverlayTemp, TestCase):
    """
    Testcase to cleanup base config after boost with vrf feature test.
    VXOA-62376: Testcase to cleanup base config after boost with vrf feature test
    author: lab_user
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        pass

    def test_zz_vrf_boost_teardown(self):
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep("Delete static routes")
        self.delete_static_routes(self.sps[0])
        self.delete_static_routes(self.sps[1])
        self.step.genStep("Remove redistribution map")
        self.remove_redistribution_map(self.sps[0], rtmap=self.redistmaps[1])
        self.remove_redistribution_map(self.sps[1], rtmap=self.redistmaps[1])
        # Delete static routes from VRs
        self.vrs = createSpecificVRInfo(["VR1", "VR5"])
        cmd_list = ['conf t',
                     'no ip route %s 255.255.255.255 %s' % (self.tb_params['tgb2-eth1'], self.tb_params['ecva-lan1']),
                     'exit']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        cmd_list = ['conf t',
                     'no ip route %s 255.255.255.255 %s' % (self.tb_params['tga2-eth1'], self.tb_params['ecvb-lan1']),
                     'exit']
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
