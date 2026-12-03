import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_configuration_persist
]
class TestVerifyLoopbackConfigurationPersist(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52901: Loopback-2 Verify Loopback interface configuration must persist across reboot
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_configuration_persist(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.reboot()
        time.sleep(30)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




