import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefDisableBGPNeighbor
]
class TestBridgeTransitLocalPrefDisableBGPNeighbor(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29751: Bridge 4 Port, BGP-Branch-Transit, Local preference, disable bgp neighbor

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VR13 as iBGP
        self.nbr_asn[13] = self.bgp_asn[5]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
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
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        """
            iBGP sessions imply that all peers in the same AS are also using the same IGP 
            between each other (OSPF is one possibility), so: 
            our appliance will not advertise routes it learned from one iBGP peer to other iBGP peers.
        """
        self.step.genStep("Routes forwarded to eBGP peer should honor route export policies")
        subnet_export_to_vr12 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr12_g2)
        vr12_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret_1 = self.BGPCli.verifySubnetExported(subnet_export_to_vr12, vr12_subnet)
        assert_true(ret_1)

        self.step.genStep("After admin down routes should be withdrawn.")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr13_g2)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        # Total number of prefixes 0
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_equal(subnet_cnt, 0)

        self.step.genStep("After Admin UP routes should be re-advertised.")
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vr13_g2)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        # Total number of prefixes 6
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_true(subnet_cnt > 0)

    def test_BridgeTransitLocalPrefDisableBGPNeighbor(self):
        self.systemVxoaBGPPhaseTwoTemp()
