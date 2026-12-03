import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_rp_compatibility_cisco
]
class TestMulticastTestMulticastVerifyIncomingOutgoingInterface(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46575: Multicast-33: Verification of RP compatibility with thrid party device Cisco
    author: ytan
    """
    def test_multicast_verify_rp_compatibility_cisco(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan0", "wan0", "lan1", "wan1"])
        time.sleep(10)
        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["VR1-G1"])
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.configMulticast(self.spsessions[1], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[1], loops=40))

        self.configPimIgmp(self.spsessions[1], interfaces=["lan0","wan0", "wan1"])
        time.sleep(10)
        self.spsessions[1].execute("no pim rp ip %s" % self.tb_para["VR1-G1"])
        self.configRP(self.spsessions[1], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.verifyStaticRP(self.spsessions[0], self.tb_para["ecva-wan1-ip"], "wan1")
        self.verifyRPF(self.spsessions[1], self.tb_para["ecva-wan1-ip"], "wan1")

        self.configTGJoin(self.tgs_info[3]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        self.sendMulticastTraffic(self.tgs_info[1]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        time.sleep(2)
        self.verifyMroute(self.spsessions[0], self.tb_para["TG2-eth1"])
        self.verifyMroute(self.spsessions[1], self.tb_para["TG2-eth1"])

        output = self.tgs_info[3]["tgsess"].execute('\003')
        assert_true("Lost/Total", output)

        self.configTGLeave(self.tgs_info[1]["tgsess"])
        self.configTGLeave(self.tgs_info[3]["tgsess"])
        self.spsessions[0].execute("no pim rp ip %s" % self.tb_para["ecva-wan1-ip"])
        self.spsessions[0].execute("write memory")
        self.spsessions[1].execute("no pim rp ip %s" % self.tb_para["ecva-wan1-ip"])
        self.spsessions[1].execute("write memory")

        self.step.genStep("Enable PIM on Cisco routers interface connaetced to SP")
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names[:1])
        self.configVR(self.vrs[0]['vr_sess'])

        self.configRP(self.spsessions[0], interface_ip=self.tb_para["VR1-G1"])
        self.configRP(self.spsessions[1], interface_ip=self.tb_para["VR1-G1"])

        self.verifyRPF(self.spsessions[0], self.tb_para["VR1-G1"], "lan0")
        self.verifyRPF(self.spsessions[1], self.tb_para["VR1-G1"], "wan1")

        self.configTGJoin(self.tgs_info[1]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        self.sendMulticastTraffic(self.tgs_info[0]["tgsess"], multicast_ip=(lab_credentials.get('ip_3148')), timeout=5)
        self.verifyMroute(self.spsessions[0], self.tb_para["TG1-eth1"])
        output = self.tgs_info[1]["tgsess"].execute('\003')
        assert_true("Lost/Total", output)

    def verifyStaticRP(self, spsession, ip, interface_name):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if ip in output and interface_name not in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, "%s is not in rp" % ip)

    def verifyRPF(self, spsession, ip, interface_name):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if ip in output and interface_name in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, "%s or %s is not in rp" % (ip, interface_name))

    def verifyMroute(self, session, ip):
        find = False
        for i in range(100):
            output = self.getMrouteTable(session)
            if ("(*," + lab_credentials.get('ip_3148') + ")") in output and ("(%s," + lab_credentials.get('ip_3148') + ")") % ip in output:
                find = True
                break
            else:
                time.sleep(3)
        assert_true(find, (lab_credentials.get('ip_3148') + " is not in mroute"))

    def configVR(self, session):
        session.execute("configure terminal")
        session.execute("ip multicast-routing distributed")
        session.execute("interface g1")
        session.execute("ip pim sparse-mode")
        session.execute("interface g2")
        session.execute("ip pim sparse-mode")
        session.execute("end")
        session.execute("configure terminal")
        session.execute("ip pim rp-address %s" % self.tb_para["VR1-G1"])
        session.execute("end")
        session.execute("write mem")

    def unconfigVR(self, session):
        session.execute("configure terminal")
        session.execute("no ip multicast-routing distributed")
        session.execute("no ip pim rp-address %s" % self.tb_para["VR1-G1"])
        session.execute("interface g1")
        session.execute("no ip pim sparse-mode")
        session.execute("interface g2")
        session.execute("no ip pim sparse-mode")
        session.execute("end")
        session.execute("write mem")

    def unconfigRP(self, session, interface_ip=(lab_credentials.get('ip_1188'))):
        self.step.genStep('Configure RP with %s.' % interface_ip)
        session.execute("no pim rp ip %s" % interface_ip)
        time.sleep(2)
        self.step.genInfo(session.execute("show pim rp"))

    def tearDown_Case(self):
        self.unconfigRP(self.spsessions[0], interface_ip=self.tb_para["VR1-G1"])
        self.unconfigRP(self.spsessions[1], interface_ip=self.tb_para["VR1-G1"])
        self.configMulticast(self.spsessions[1], status="disable")
        self.unconfigVR(self.vrs[0]['vr_sess'])



