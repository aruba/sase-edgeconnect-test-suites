import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.TestILRMVerifyRouteChangesAfterBGPFlaps
]
class TestILRMVerifyRouteChangesAfterBGPFlaps(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-43971: Test verify bgp learned routes withdraw and re-populate well after bgp flaps a lot of times.
        connect to appliance and config bgp
        connect to VR and config bgp
        wait until bgp is Active, and bgp peer to VR state to be Established
        Check if we have any bgp learned routes from VR on SP, If we not, we fail the test

        while loop for 10 times to:
            bring down bgp peer on the VR
            bring up bgp peer on the VR
        Finally bring down the bgp peer on the VR
        wait until bgp peer to VR state to be Active
        Check if we have any bgp learned routes from VR on SP, If we do, we fail the test

        Now bring up the BGP peer on the VR
        wait until bgp peer to VR state to be Established
        Check if we have any bgp learned routes from VR on SP, If we not, we fail the test

        while loop for 10 times to:
            bring down the BGP peer to VR on SP
            bring up the BGP peer to VR on SP
        Finally bring down the BGP peer to VR on SP
        wait until bgp peer to VR state to be Admin Down
        Check if we have any bgp learned routes from VR on SP, if we do, we fail the test

        Now bring up the BGP peer to VR on SP
        wait until bgp peer to VR state to be Established
        Check if we have any bgp learned routes from VR on SP, If we not, we fail the test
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
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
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

    def before(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

    def __verifyBGPLearnedRoutesWithdraw(self):
        self.step.genStep("Check if we have any bgp learned routes from VR on SP, If we do, we fail the test")
        subnet_import_from_vr = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr1_g2)
        assert_equal(len(subnet_import_from_vr), 0)

    def __verifyBGPLearnedRoutesPopulated(self):
        self.step.genStep("Check if we have any bgp learned routes from VR on SP, If we not, we fail the test")
        subnet_import_from_vr = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr1_g2)
        assert_true(len(subnet_import_from_vr) > 0)

        self.step.genStep("And verify Appliance should learn all routes from VR")
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        time.sleep(10)
        vr1_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecva_wan0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr1_adv_subnet, sp_subnet)
        assert_true(ret)

    def verifyBGPAdvertise(self):
        self.__verifyBGPLearnedRoutesPopulated()

        self.step.genStep("Loop 10 times to: bring down bgp peer and then bring up bgp peer on the VR")
        for num in range(1, 11):
            self.step.genStep("Loop %s/10 times to bring down bgp peer on the VR" % num)
            enableDisableVRInterface(self.vrs[0]['vr_sess'], 'disable', 2)
            time.sleep(5)
            self.step.genStep("Loop %s/10 times to bring up bgp peer on the VR" % num)
            enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)
            time.sleep(5)

        self.step.genStep("Finally bring down the bgp peer on the VR")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'disable', 2)

        self.step.genStep("Wait until bgp peer to VR state to be: Active")
        time.sleep(15)
        self.verifyBGPStatus(0, self.vr1_g2, 'Active')
        self.__verifyBGPLearnedRoutesWithdraw()

        self.step.genStep("Now bring up the BGP peer on the VR")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

        self.step.genStep("Wait until bgp peer to VR state to be: Established")
        time.sleep(15)
        self.verifyBGPStatus(0, self.vr1_g2, 'Established')
        self.__verifyBGPLearnedRoutesPopulated()

        self.step.genStep("Loop 10 times to: bring down BGP peer to VR on SP and bring up BGP peer to VR on SP")
        for num in range(1, 11):
            self.step.genStep("Loop %s/10 times to bring down BGP peer to VR on SP" % num)
            self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_g2)
            time.sleep(5)
            self.step.genStep("Loop %s/10 times to bring up BGP peer to VR on SP" % num)
            self.spsessions[0].execute('bgp neighbor %s enable' % self.vr1_g2)
            time.sleep(5)

        self.step.genStep("Finally bring down BGP peer to VR on SP")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_g2)

        self.step.genStep("Wait until bgp peer to VR state to be: Admin Down")
        time.sleep(15)
        self.verifyBGPStatus(0, self.vr1_g2, 'Admin Down')
        self.__verifyBGPLearnedRoutesWithdraw()

        self.step.genStep("Now bring up BGP peer to VR on SP")
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vr1_g2)

        self.step.genStep("Wait until bgp peer to VR state to be: Established")
        time.sleep(15)
        self.verifyBGPStatus(0, self.vr1_g2, 'Established')
        self.__verifyBGPLearnedRoutesPopulated()

    def after(self):
        self.step.genStep("Make sure to bring up interface VR2 G2")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

    def test_ILRMVerifyRouteChangesAfterBGPFlaps(self):
        self.systemVxoaBGPPhaseTwoTemp()