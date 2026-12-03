import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.loopback_mini,
    pytest.mark.test_verify_loopback_used_for_management
]
class TestVerifyLoopbackUsedForManagement(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52906: Loopback-8 Verify that loopback interface can be used for management
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_used_for_management(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.step.genStep("Make sure that appropriate routes are added in TG1 and appliance")
        self.tga["tgsess"].execute(("ip route add " + lab_credentials.get('ip_0013') + "/32 via " + lab_credentials.get('ip_1514') + " dev eth1"))
        self.tga["tgsess"].execute("ip route")

        time.sleep(2)
        self.step.genStep("Use command below to ssh from TG1")
        output = self.tga["tgsess"].execute(("sshpass -p admin ssh admin@" + lab_credentials.get('ip_0013')), timeout=20)
        self.step.genInfo(output)
        assert_true("auto6-ecva >" in output)
        output = self.tga["tgsess"].execute("exit", timeout=5)

        self.spsessions[0].execute("no interface lo1 virtual loopback")
        output = self.spsessions[0].execute("show interface lo1", timeout=10)
        assert_true("Unknown interface lo1" in output)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            self.tga["tgsess"].execute(("ip route del " + lab_credentials.get('ip_0013') + "/32 via " + lab_credentials.get('ip_1514') + " dev eth1"))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




