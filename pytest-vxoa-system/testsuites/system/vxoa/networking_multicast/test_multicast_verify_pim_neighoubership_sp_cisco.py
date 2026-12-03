import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_pim_neighoubership_sp_cisco
]
class TestMulticasttestMulticastVerifyPimNeighoubershipSpCisco(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46572: Multicast-18:Verification of PIM neighoubership between SP appliances and Cisco
    author: ytan
    """
    def test_multicast_verify_pim_neighoubership_sp_cisco(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan0", "wan0"])

        self.step.genStep("3. Enable PIM on Cisco routers interface connaetced to SP")
        self.configVR(self.vrs[0]['vr_sess'])

        time.sleep(10)
        self.verifyNeighbors(self.spsessions[0])

    def configVR(self, session):
        session.execute("configure terminal")
        session.execute("interface g1")
        session.execute("ip pim sparse-mode")
        session.execute("end")
        session.execute("write mem")

    def unconfigVR(self, session):
        session.execute("configure terminal")
        session.execute("interface g1")
        session.execute("no ip pim sparse-mode")
        session.execute("end")
        session.execute("write mem")

    def verifyNeighbors(self, spsession):
        """
        sqamc-ecva (config) # show pim neighbors
        Neighbour-IP Address                     IfName                         Neighbour-DR-Priority          Neighbour-Generation-ID
        <redacted-ip>                            lan0                           1                              3693589336
        """
        find = False
        for i in range(100):
            output = self.getNeighbors(spsession)
            if self.tb_para["VR1-G1"] in output and "lan0" in output:
                find = True
                break
            else:
                time.sleep(5)
        assert_true(find, "%s is not in Neighbors of appliance" % self.tb_para["VR1-G1"])

    def tearDown_Case(self):
        self.unconfigVR(self.vrs[0]['vr_sess'])






