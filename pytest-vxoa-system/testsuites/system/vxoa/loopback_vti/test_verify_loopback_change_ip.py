import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_change_ip
]
class TestVerifyLoopbackChangeIP(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52902: Loopback-3 Verify changing the IP address of an existing interface
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_change_ip(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_2374')), netmask=('255.255.255.0'))
        time.sleep(5)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_2374')), netmask=('255.255.255.0'))

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




