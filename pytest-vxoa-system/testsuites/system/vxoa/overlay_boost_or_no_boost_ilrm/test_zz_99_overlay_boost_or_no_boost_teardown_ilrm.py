import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_overlay_boost_common_ilrm,
    pytest.mark.overlays_boosts_and_no_boost_mini_ilrm,
    pytest.mark.test_zz_99_overlay_boost_or_no_boost_teardown_ilrm
]
class TestZz99OverlayBoostOrNoBoostTeardownIlrm(SystemVxoaBoostAndNoBoostPerOverlayIlrmTemp, TestCase):
    """
    Testcase to cleanup base config after overlay boost in ILRM mode.
    VXOA-62353: Testcase to cleanup base config after overlay boost in ILRM mode. 
    author: lab_user
    """

    def init(self):
        self.static_route_unconfig_vr1 = ['conf t', 'no ip route %s %s %s' % (
                 self.tb_para['tgb2-eth1'], self.mask_32bit, self.tb_para['ecva-lan1']), 'end']
        self.static_route_unconfig_vr5 = ['conf t', 'no ip route %s %s %s' % (
                 self.tb_para['tga2-eth1'], self.mask_32bit, self.tb_para['ecvb-lan1']), 'end']
        self.vrs = createSpecificVRInfo(vr_names=self.vr_names)

    def test_zz_99_overlay_boost_or_no_boost_setup_ilrm(self):
        self.delete_static_routes(self.sps[0])
        self.delete_static_routes(self.sps[1])
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_unconfig_vr1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=self.static_route_unconfig_vr5)
