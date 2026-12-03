import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_05
]
class Test_BGP_Local_ASN_TC_05(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50329: BGP Local ASN - TC5: Enable Include BGP local ASN
                and verify appliance redistributes eBGP learned route with its own ASN to other SP peers.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }
        self.extra_as_path = '408 935 1900 18620'

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("Change eBGP on VR2 to send extra as-path prepend '%s' for testing" % self.extra_as_path)
        self.step.genInfo(self.vrs)

        ret1 = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret1)
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute("route-map HJR permit 10")
        self.vrs[1]['vr_sess'].execute("set as-path prepend %s" % self.extra_as_path)
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)
        ret2 = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret2)

        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr2_g2, wait_time=15)
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        self.verifyBGPStatus(0, self.vr2_g2, "Established")
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify appliance redistributes eBGP learned routes")
        self.step.genStep("with its own ASN# along with ebgp peer's ASN to all remote SP peers.")
        # ASN
        exp_ebgp_route = self.bgp_on_vr['1']['subnet']
        self.step.genStep("exp_ebgp_route: %s" % exp_ebgp_route)
        # ecva
        exp_asn_1 = "%s %s" % (self.bgp_on_vr['1']['asn'], self.extra_as_path)
        exp_asn_1 = str(exp_asn_1).replace(' ', ' ,')
        ret11 = self.BGPCli.verifyExpectedRouteASPath(self.spsessions[0], exp_ebgp_route, exp_asn_1)
        assert_true(ret11)
        # ecvc
        exp_asn_2 = "%s ,%s" % (self.bgp_on_sp['0']['config'][1], exp_asn_1)
        ret22 = self.BGPCli.verifyExpectedRouteASPath(self.spsessions[1], exp_ebgp_route, exp_asn_2)
        assert_true(ret22)

    def after(self):
        self.step.genStep("Remove eBGP on VR2 to send extra as-path prepend %s for testing" % self.extra_as_path)
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute("route-map HJR permit 10")
        self.vrs[1]['vr_sess'].execute("no set as-path prepend %s" % self.extra_as_path)
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)
        ret2 = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret2)

    def test_BGP_Local_ASN_TC_05(self):
        self.systemVxoaBGPLocalASNTemp()
