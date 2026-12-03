import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_static_rp_and_rpf
]
class TestMulticastTestMulticastVerifyStaticRPAndRPF(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46573: Multicast-20 : Verification of static SP RP configuration and RPF (toward RP) on PIM routers
    author: ytan
    """
    def test_multicast_verify_static_rp_and_rpf(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["wan1"])
        time.sleep(10)
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecva-wan1-ip"])

        self.configMulticast(self.spsessions[1], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[1], loops=40))

        self.configPimIgmp(self.spsessions[1], interfaces=["wan1"])
        time.sleep(10)
        self.configRP(self.spsessions[1], interface_ip=self.tb_para["ecva-wan1-ip"])
        time.sleep(10)
        self.verifyStaticRP(self.spsessions[0])
        self.verifyRPF(self.spsessions[1])

    def verifyStaticRP(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecva-wan1-ip"] in output and "wan1" not in output:
                find = True
                break
            else :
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




