import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitASPathAffectRoutePolicies
]
class TestDHRMTransitASPathAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30005: DHRM, BGP-Branch-Transit, Route policies effected by AS-Path

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR10 as iBGP
        self.nbr_asn[10] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[4]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[10],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[10],
                'metric': self.vr_bgp_med[10],
                'neighbor': [
                    [self.ecve_wan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[10]
            },
            '1': {
                'asn': self.nbr_asn[11],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[11],
                'metric': self.vr_bgp_med[11],
                'neighbor': [
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Routes forwarded to peer should honor route export policies")
        subnet_export_to_vr11 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr11_v3)
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        vr11_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr11, vr11_subnet)
        assert_true(ret)

        self.step.genStep("For inbound iBGP routes should not appended with ASN")
        vr_sess_0 = self.vrs[0]['vr_sess']
        ret1 = verifyRouteAppendedWithASN(vr_sess_0, self.ecve_wan0, self.bgp_asn[4], self.as_path[0], 'iBGP')
        assert_true(ret1)
        self.step.genStep("For inbound eBGP routes should be appended with ASN")
        vr_sess_1 = self.vrs[1]['vr_sess']
        ret2 = verifyRouteAppendedWithASN(vr_sess_1, self.ecve_lan0, self.bgp_asn[4], self.as_path[1], 'eBGP')
        assert_true(ret2)
        ret3 = verifyRouteAppendedWithASN(vr_sess_1, self.ecve_vn30, self.bgp_asn[4], self.as_path[2], 'eBGP')
        assert_true(ret3)

    def test_DHRMTransitASPathAffectRoutePolicies(self):
        self.systemVxoaBGPPhaseTwoTemp()