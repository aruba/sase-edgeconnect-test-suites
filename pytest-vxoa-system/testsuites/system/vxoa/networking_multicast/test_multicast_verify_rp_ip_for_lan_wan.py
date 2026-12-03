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
    pytest.mark.test_multicast_verify_rp_ip_for_lan_wan
]
class TestMulticastVerifyMulticastVerifyRPIpForLanWan(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46576: Multicast-34 : Verification of RP with IP address configured for LAN and WAN interafcaces
    author: ytan
    """
    def test_multicast_verify_rp_ip_for_lan_wan(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan0", "wan0", "lan1", "wan1"])
        time.sleep(10)
        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["ecva-wan0-ip"])
        self.spsessions[1].execute("no pim rp ip %s" % self.tb_para["ecva-wan0-ip"])
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.configMulticast(self.spsessions[1], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[1], loops=40))

        self.configPimIgmp(self.spsessions[1], interfaces=["lan0", "wan0", "wan1"])
        time.sleep(10)
        self.configRP(self.spsessions[1], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.removeRouteForLan0(self.spsessions[1])
        self.verifyStaticRP(self.spsessions[0])
        self.verifyRPF(self.spsessions[1])

        self.configTGJoin(self.tgs_info[3]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')))
        self.sendMulticastTraffic(self.tgs_info[1]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')))
        time.sleep(5)
        self.verifyMrouteForRP(self.spsessions[0], ip=self.tb_para["TG2-eth1"])
        self.verifyMrouteForNonRP(self.spsessions[1], ip=self.tb_para["TG2-eth1"])

        self.step.genStep(("Repeat the test case changing rp " + lab_credentials.get('ip_1369') + " (ip address of LAN interface of ECVA)"))
        self.configTGLeave(self.tgs_info[1]["tgsess"])
        self.configTGLeave(self.tgs_info[3]["tgsess"])

        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["ecva-wan1-ip"])
        self.spsessions[0].execute("write memory")
        self.spsessions[1].execute("no pim rp ip %s" % self.tb_para["ecva-wan1-ip"])
        self.spsessions[1].execute("write memory")
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecva-lan1-ip"])

        self.configRP(self.spsessions[1], interface_ip=self.tb_para["ecva-lan1-ip"])

        time.sleep(30)
        output = self.getRPTable(self.spsessions[0])
        assert_true(self.tb_para["ecva-lan1-ip"] in output)
        output = self.getRPTable(self.spsessions[1])
        assert_true(self.tb_para["ecva-lan1-ip"] in output)

        self.addRouteForLan0(self.spsessions[1])
        self.configTGJoin(self.tgs_info[3]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')))
        self.sendMulticastTraffic(self.tgs_info[1]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')))
        time.sleep(5)
        self.verifyMrouteForRP(self.spsessions[0], ip=self.tb_para["TG2-eth1"])
        self.verifyMrouteForNonRP(self.spsessions[1], ip=self.tb_para["TG2-eth1"])
        output = self.tgs_info[3]["tgsess"].execute('\003')
        assert_true("Lost/Total", output)

    def removeRouteForLan0(self, session):
        session.execute(("show subnet debug lookup route " + lab_credentials.get('ip_1376')))
        self.step.genInfo("Remove a route on spb for lan0")
        session.execute(("no subnet " + lab_credentials.get('ip_1375') + "/24 nexthop " + lab_credentials.get('ip_1377') + " interface default"))
        session.execute(("show subnet debug lookup route " + lab_credentials.get('ip_1376')))

    def addRouteForLan0(self, session):
        self.step.genInfo("Add a route on spb for lan0")
        session.execute(("subnet " + lab_credentials.get('ip_1375') + "/24 nexthop " + lab_credentials.get('ip_1377') + " interface default"))
        session.execute(("show subnet debug lookup route " + lab_credentials.get('ip_1376')))

    def verifyStaticRP(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecva-wan1-ip"] in output and "wan1" not in output:
                find = True
                break
            else :
                time.sleep(10)
        assert_true(find, "%s is not in rp" % self.tb_para["ecva-wan1-ip"])

    def verifyRPF(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecva-wan1-ip"] in output and "wan1" in output:
                find = True
                break
            else:
                time.sleep(10)
        assert_true(find, "%s or wan1 is not in rp" % self.tb_para["ecva-wan1-ip"])

    def verifyMrouteForRP(self, session, ip=""):
        find = False
        for i in range(100):
            output = self.getMrouteTable(session).splitlines()
            for line in output:
                fields = line.split()
                if len(fields) >= 3 and fields[0] == ("(%s," + lab_credentials.get('ip_3148') + ")") % ip and fields[1] == "lan1" and fields[2] == "wan1":
                    find = True
                    break
            if find:
                return
            else:
                time.sleep(3)
        assert_true(find, "mroute is not right on RP")

    def verifyMrouteForNonRP(self, session, ip=""):
        find = False
        for i in range(100):
            output = self.getMrouteTable(session).splitlines()
            for line in output:
                fields = line.split()
                if len(fields) >= 3 and fields[0] == ("(%s," + lab_credentials.get('ip_3148') + ")") % ip: # and fields[1] == "wan1" and fields[2] == "lan0":
                    find = True
                    break
            if find:
                return
            else:
                time.sleep(3)
        assert_true(find, "mroute is not right on Non-RP")

    def tearDown_Case(self):
        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["ecva-lan1-ip"])
        self.spsessions[0].execute("write memory")
        self.spsessions[1].execute("no pim rp ip %s" % self.tb_para["ecva-lan1-ip"])
        self.spsessions[1].execute("write memory")
        self.configMulticast(self.spsessions[1], status="disable")
