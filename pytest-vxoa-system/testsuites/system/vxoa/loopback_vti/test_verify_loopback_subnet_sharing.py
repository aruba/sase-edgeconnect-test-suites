import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.loopback_mini,
    pytest.mark.test_verify_loopback_subnet_sharing
]
class TestVerifyLoopbackSubnetSharing(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52984: TE-712 Automation Task for VXOA-50395 automatically including loopback addresses in subnet sharing
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)
        ip_pairs = [[(lab_credentials.get('ip_1517')), (lab_credentials.get('ip_1497'))]]
        self.enableSubnetSharingAndAddLocal()
        self.createTunnels(self.spsessions, ip_pairs, "udp")

    def test_verify_loopback_subnet_sharing(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        output = self.spsessions[1].execute("show subnet learned")
        assert_false((lab_credentials.get('ip_0012') + "/24") in output)
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

        time.sleep(5)
        output = ""
        for i in range(10):
            output = self.spsessions[1].execute("show subnet learned")
            if (lab_credentials.get('ip_0012') + "/24") in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_0012') + "/24") in output)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




