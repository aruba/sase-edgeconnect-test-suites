import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitASPathAffectRoutePolicies
]
class TestBridgeTransitASPathAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29969: Bridge 4 Port, BGP-Branch-Transit, Route policies effected by AS-Path

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VR12 as iBGP
        self.nbr_asn[12] = self.bgp_asn[5]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht],
                ],
                'subnet': self.user_subnet_on_sp[5]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[12],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[12],
                'metric': self.vr_bgp_med[12],
                'neighbor': [
                    [self.ecvf_bvi0, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[12]
            },
            '1': {
                'asn': self.nbr_asn[13],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[13],
                'metric': self.vr_bgp_med[13],
                'neighbor': [
                    [self.ecvf_bvi1, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[13]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Routes forwarded to peer should honor route export policies")
        time.sleep(15)
        subnet_export_to_vr13 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr13_g2)
        time.sleep(15)
        vr13_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr13, vr13_subnet)
        assert_true(ret)

        self.step.genStep("For inbound iBGP routes should not appended with ASN")
        vr_sess_0 = self.vrs[0]['vr_sess']
        ret1 = verifyRouteAppendedWithASN(vr_sess_0, self.ecvf_bvi0, self.bgp_asn[5], self.as_path[1], 'iBGP')
        assert_true(ret1)
        self.step.genStep("For inbound eBGP routes should be appended with ASN")
        vr_sess_1 = self.vrs[1]['vr_sess']
        ret2 = verifyRouteAppendedWithASN(vr_sess_1, self.ecvf_bvi1, self.bgp_asn[5], self.as_path[2], 'eBGP')
        assert_true(ret2)

    def test_BridgeTransitASPathAffectRoutePolicies(self):
        self.systemVxoaBGPPhaseTwoTemp()