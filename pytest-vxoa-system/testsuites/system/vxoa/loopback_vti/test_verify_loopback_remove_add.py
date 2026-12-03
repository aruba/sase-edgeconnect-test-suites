import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_remove_add
]
class TestVerifyLoopbackRemoveAdd(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52905: Loopback-7 Verify it allows adding/removing loopback interface
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_remove_add(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        self.step.genStep("Use command below for removing loopback interface")
        self.spsessions[0].execute("no interface lo1 virtual loopback")
        output = self.spsessions[0].execute("show interface lo1")
        assert_true("Unknown interface lo1" in output)

        time.sleep(2)
        self.step.genStep("Add lo1 interface")
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0120')), netmask=('255.255.255.0'))
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0120')), netmask=('255.255.255.0'))

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




