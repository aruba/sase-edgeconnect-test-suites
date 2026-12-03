import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_branch,
    pytest.mark.bgp2_bridge_med,
    pytest.mark.TestBridgeBranchMEDDisableBGPNeighbor
]
class TestBridgeBranchMEDDisableBGPNeighbor(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30083: Bridge 4 Port, BGP-Branch, MED disable bgp neighbor

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
        subnet_export_to_vr12 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr12_g2)
        time.sleep(10)
        vr12_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr12, vr12_subnet)
        assert_true(ret)

        self.step.genStep("After admin down routes should be withdrawn.")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr12_g2)
        self.step.genStep("Sleep 30 seconds to update BGP route import/export")
        time.sleep(30)

        ret = self.vrs[0]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecvf_bvi0)
        # Total number of prefixes 0
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_equal(subnet_cnt, 0)

        self.step.genStep("After Admin UP routes should be re-advertised.")
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vr12_g2)
        self.step.genStep("Sleep 30 seconds to update BGP route import/export")
        time.sleep(30)

        ret = self.vrs[0]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecvf_bvi0)
        # Total number of prefixes 6
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_true(subnet_cnt > 0)

    def test_BridgeBranchMEDDisableBGPNeighbor(self):
        self.systemVxoaBGPPhaseTwoTemp()