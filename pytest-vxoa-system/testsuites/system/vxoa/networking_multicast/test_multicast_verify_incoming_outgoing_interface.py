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
    pytest.mark.test_multicast_verify_incoming_outgoing_interface
]
class TestMulticastVerifyIncomingOutgoingInterface(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46574: Multicast-28 : Verification of show pim mroute *,G and S,G and Incoming/outgoing interface
    author: ytan
    """
    def test_multicast_verify_incoming_outgoing_interface(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan1", "wan1"])
        time.sleep(10)
        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["ecva-wan0-ip"])
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.configMulticast(self.spsessions[1], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[1], loops=40))

        self.configPimIgmp(self.spsessions[1], interfaces=["lan0","wan0", "wan1"])
        time.sleep(10)
        self.configRP(self.spsessions[1], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.verifyStaticRP(self.spsessions[0])
        self.verifyRPF(self.spsessions[1])

        self.configTGJoin(self.tgs_info[3]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        self.sendMulticastTraffic(self.tgs_info[1]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        time.sleep(2)
        self.verifyMroute(self.spsessions[0])
        self.verifyMroute(self.spsessions[1])

    def verifyStaticRP(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecva-wan1-ip"] in output and "wan1" not in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, "%s is not in rp" % self.tb_para["ecva-wan1-ip"])

    def verifyRPF(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecva-wan1-ip"] in output and "wan1" in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, "%s or wan1 is not in rp" % self.tb_para["ecva-wan1-ip"])

    def verifyMroute(self, session):
        find = False
        for i in range(100):
            output = self.getMrouteTable(session)
            if ("(*," + lab_credentials.get('ip_3148') + ")") in output and ("(%s," + lab_credentials.get('ip_3148') + ")") % self.tb_para["TG2-eth1"] in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, (lab_credentials.get('ip_3148') + " is not in mroute"))

    def tearDown_Case(self):
        self.configMulticast(self.spsessions[1], status="disable")



