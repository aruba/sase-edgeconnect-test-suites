import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.loopback_mini,
    pytest.mark.test_verify_loopback_with_traffic
]
class TestVerifyLoopbackWithTraffic(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52904: Loopback-5 Verify loopback interface with traffic
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_with_traffic(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        self.step.genStep("Make sure that appropriate routes are added in TG1 and appliance")
        self.tga["tgsess"].execute(("ip route add " + lab_credentials.get('ip_0013') + "/32 via " + lab_credentials.get('ip_1514') + " dev eth1"))
        self.tga["tgsess"].execute("ip route")

        time.sleep(2)
        self.step.genStep(("Use TG1 to Ping loopback interface " + lab_credentials.get('ip_0013')))
        output = self.tga["tgsess"].execute(("ping " + lab_credentials.get('ip_0013') + " -c 10"))
        self.step.genInfo(output)
        assert_true("10 received" in output)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            self.tga["tgsess"].execute(("ip route del " + lab_credentials.get('ip_0013') + "/32 via " + lab_credentials.get('ip_1514') + " dev eth1"))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




