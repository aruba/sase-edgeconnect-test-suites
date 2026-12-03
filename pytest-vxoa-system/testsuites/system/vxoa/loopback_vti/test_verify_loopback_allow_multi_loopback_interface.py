import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.loopback_mini,
    pytest.mark.test_verify_loopback_allow_multi_loopback_interface
]
class TestVerifyLoopbackAllowMultiLoopbackInterface(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52909: Loopback-11 Verify that it allows multiple loopback interface on appliance
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        # deleteTunnel(self.spsessions)

    def test_verify_loopback_allow_multi_loopback_interface(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        json_data = {}
        appliancePostBySp(RestURL.LOOPBACK, json_data, self.sps[0])
        time.sleep(2)
        self.step.genStep("Create 25 loopback interface")
        for i in range(1, 26):
            self.createLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i), ip_address="{0}.{0}.{0}.{0}".format(i), netmask='255.255.255.0')
        # Sometimes CLI response is out of sync, so following line is added
        time.sleep(2)
        val = self.before
        self.step.genStep("Verify loopback interfaces' status before reboot")
        for i in range(1, 26):
            self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i), ip_address="{0}.{0}.{0}.{0}".format(i), netmask='255.255.255.0')
        time.sleep(2)
        self.reboot()
        self.step.genStep("Verify loopback interfaces' status after reboot")
        for i in range(1, 26):
            self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i), ip_address="{0}.{0}.{0}.{0}".format(i), netmask='255.255.255.0')

    def tearDown_Case(self):
        try:
            for i in range(1, 26):
                self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




