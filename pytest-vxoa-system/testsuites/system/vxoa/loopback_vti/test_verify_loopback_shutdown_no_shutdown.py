import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_shutdown_no_shutdown
]
class TestVerifyLoopbackShutdownNoShutdown(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52903: Loopback-4 Verify loopback interface after shut/no shut
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_shutdown_no_shutdown(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        self.step.genStep("Use command below to shutdown interface")
        self.spsessions[0].execute("interface lo1 shutdown")
        self.spsessions[0].execute("show interface lo1")

        time.sleep(2)
        self.step.genStep("Use command below to bring up interface")
        self.spsessions[0].execute("no interface lo1 shutdown")
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




