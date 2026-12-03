import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_mrtrd_process
]
class TestMulticastVerifyMrtrdProcess(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-46568: Multicast-1 :Verification of mrtrd process (multicast enable/disable)
    author: ytan
    """

    def test_multicast_verify_mrtrd_process(self):
        self.systemMulticastTemp()

    def systemMulticastTemp(self):
        assert_true(self.verifyMulticastDisabled(self.spsessions[0], loops=1))

        self.configMulticast(self.spsessions[0], status = "enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0]))

        self.configMulticast(self.spsessions[0], status="disable")
        assert_true(self.verifyMulticastDisabled(self.spsessions[0], loops=1))

        self.configMulticast(self.spsessions[0], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0]))

        self.reboot(self.spsessions[0])
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        assert_true(self.verifyMulticastEnabled(self.spsessions[0]))

    def reboot(self, sess):
        sess.execute("wr m")
        sess.execute("reboot noconfirm")
        session.waitForAppliancesToReboot([sess])
        self.step.genStep("Wait 120 seconds to reboot" )
        time.sleep(120)