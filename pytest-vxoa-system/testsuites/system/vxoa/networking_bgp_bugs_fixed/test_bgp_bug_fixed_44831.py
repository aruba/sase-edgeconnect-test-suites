import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44831
]
class Test_BGP_Bug_Fixed_44831(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-44951: BGP routes should be removed when the neighbor state goes down
    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }
        self.usr_subnet = {
            (lab_credentials.get('ip_2433')): [(lab_credentials.get('ip_1271'))],
            (lab_credentials.get('ip_2455')): [(lab_credentials.get('ip_1270'))]
        }
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def before(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        self.step.genStep("Config some static subnet with different nexthop on VR12")
        for key in self.usr_subnet:
            sn = str(key)
            nh = self.usr_subnet[sn][0]
            configVRRoutes(self.vrs[0]['vr_sess'], sn, nh, 'add')

    def verifyBGPAdvertise(self):
        self.step.genStep("Verify appliance should learn all routes from peer VR12")
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        time.sleep(10)
        vr12_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr12_adv_subnet, sp_subnet)
        assert_true(ret)

    def verifyBGPBehavior(self):
        self.step.genStep("Bring down the bgp neighbor on the router's side")

        self.step.genStep("Shutdown the interface VR12 G2")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'disable', 2)

        self.step.genStep("Sleep 90 seconds for BGP session flap")
        time.sleep(90)

        self.step.genStep("BGP neighbor should be down")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr12_g2, self.nbr_states[2])
        assert_true(ret)

        self.step.genStep("BGP neighbor routes should be withdrawn")
        nbr_route = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr12_g2)
        assert_equal(len(nbr_route), 0)

        self.step.genStep("Regain VRs connection")
        self.vrs = createSpecificVRInfo(self.vr_names)

        self.step.genStep("Bring up VR12 G2, Once connectivity restored")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

        self.step.genStep("Sleep 90 seconds for BGP session flap")
        time.sleep(90)

        self.step.genStep("BGP neighbour Established")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr12_g2, self.nbr_states[-1])
        assert_true(ret)

        self.verifyBGPAdvertise()

    def after(self):
        self.step.genStep("Bring up VR12 G2 again to make sure interface is up")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

        self.step.genStep("Remove those static subnet with different nexthop from VR12")
        for key in self.usr_subnet:
            sn = str(key)
            nh = self.usr_subnet[sn][0]
            configVRRoutes(self.vrs[0]['vr_sess'], sn, nh, 'remove')

    def test_BGP_Bug_Fixed_44831(self):
        self.systemVxoaBGPPhaseTwoTemp()