import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_branch,
    pytest.mark.TestILRMBranchMEDDisableBGPNeighbor
]
class TestILRMBranchMEDDisableBGPNeighbor(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30070: ILRM 4 Port, BGP-Branch, MED disable bgp neighbor

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[1]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[1],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[1],
                'metric': self.vr_bgp_med[1],
                'neighbor': [
                    [self.ecva_wan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[1]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Routes forwarded to peer should honor route export policies")
        subnet_export_to_vr1 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr1_g2)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        vr1_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr1, vr1_subnet)
        assert_true(ret)

        self.step.genStep("After admin down routes should be withdrawn.")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_g2)

        self.step.genStep("Sleep 30 seconds to update BGP route import/export")
        time.sleep(30)

        ret = self.vrs[0]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecva_wan0)
        # Total number of prefixes 0
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_equal(subnet_cnt, 0)

        self.step.genStep("After Admin UP routes should be re-advertised.")
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vr1_g2)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        ret = self.vrs[0]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.ecva_wan0)
        # Total number of prefixes 6
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_true(subnet_cnt > 0)

    def test_ILRMBranchMEDDisableBGPNeighbor(self):
        self.systemVxoaBGPPhaseTwoTemp()