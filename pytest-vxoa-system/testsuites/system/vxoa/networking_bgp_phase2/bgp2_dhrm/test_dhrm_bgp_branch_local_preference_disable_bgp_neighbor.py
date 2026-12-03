import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_branch,
    pytest.mark.TestDHRMBranchLocalPrefDisableBGPNeighbor
]
class TestDHRMBranchLocalPrefDisableBGPNeighbor(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29764: DHRM, BGP-Branch, Local preference, disable bgp neighbor

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR11 as iBGP
        self.nbr_asn[11] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Routes forwarded to peer should honor route export policies")
        subnet_export_to_vr11 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr11_g2)
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        vr11_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr11, vr11_subnet)
        assert_true(ret)

        self.step.genStep("After admin down routes should be withdrawn.")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr11_g2)

        self.step.genStep("Sleep 45 seconds")
        time.sleep(45)

        # ret = self.vrs[1]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecve_lan0)
        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        # Total number of prefixes 0
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_equal(subnet_cnt, 0)

        self.step.genStep("After Admin UP routes should be re-advertised.")
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vr11_g2)

        self.step.genStep("Sleep 45 seconds")
        time.sleep(45)

        # ret = self.vrs[1]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecve_lan0)
        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        # Total number of prefixes 6
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_true(subnet_cnt > 0)

    def test_DHRMBranchLocalPrefDisableBGPNeighbor(self):
        self.systemVxoaBGPPhaseTwoTemp()