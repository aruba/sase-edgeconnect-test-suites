import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_comp_igmpv2_host_membership_joinreportleave
]
class TestMulticasttestIgmpv2HostMembership(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46570: Multicast-8: Verification of compatibility with IGMPv2 host  Membership Report  Join/report/Leave
    author: ytan
    """
    def test_multicast_verify_comp_igmpv2_host_membership_joinreportleave(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan0", "wan0"])
        time.sleep(10)
        self.configRP(self.spsessions[0], interface_ip=(lab_credentials.get('ip_1374')))

        self.step.genStep("Congigure IGMP version V2 on Cisco router interface VR1 , connected to SP LAN interafce")
        self.verifyMulticastRoute(self.spsessions[0], self.vrs[0]["vr_sess"], type="vr", version="2")

    def configTGLeave(self, session):
        self.step.genStep('Configure tg to leave.')
        session.execute("configure terminal")
        session.execute("interface g1 down")
        session.execute("end")

    def bringBackInterface(self, session):
        session.execute("configure terminal")
        session.execute("interface g1 up")
        session.execute(("no ip igmp join-group " + lab_credentials.get('ip_3148')))
        session.execute("end")
        session.execute("write memory")

    def tearDown_Case(self):
        self.bringBackInterface(self.vrs[0]["vr_sess"])






