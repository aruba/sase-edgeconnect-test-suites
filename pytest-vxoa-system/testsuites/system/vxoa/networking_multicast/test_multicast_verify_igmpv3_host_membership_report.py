import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_igmpv3_host_membership_report
]
class TestMulticasttestIgmpv3HostMembership(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46569: Multicast-3 : Verification of  IGMPv3 host Membership Report -  Join/Leave
    author: ytan
    """
    def test_multicast_verify_igmpv3_host_membership_report(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interfaces=["lan0", "wan0"])
        time.sleep(10)
        self.configRP(self.spsessions[0], interface_ip=(lab_credentials.get('ip_1374')))
        self.step.genStep("Testing on lan0")
        self.verifyMulticastRoute(self.spsessions[0], self.vrs[0]["vr_sess"], type="vr")

        self.step.genStep("Testing on wan0")
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names[:2])
        self.verifyMulticastRoute(self.spsessions[0], self.vrs[1]["vr_sess"], type="vr")

        self.configPimIgmp(self.spsessions[0], interfaces=["lan1", "wan1"])
        self.step.genStep("Testing on lan1")
        self.verifyMulticastRoute(self.spsessions[0], self.tgs_info[1]["tgsess"], type="tg")
        self.step.genStep("Testing on wan1")
        self.spsessions[1].execute(("ip route " + lab_credentials.get('ip_3147') + " /8 " + lab_credentials.get('ip_1377') + " wan1"))
        time.sleep(10)
        self.verifyMulticastRoute(self.spsessions[0], self.spsessions[1], type="appliance")

