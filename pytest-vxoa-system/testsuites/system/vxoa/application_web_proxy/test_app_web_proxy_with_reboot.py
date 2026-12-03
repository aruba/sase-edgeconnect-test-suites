import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_reboot,
    pytest.mark.skip()
]
class TestWebProxyWithReboot(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41511:ILRM,post reboot proxy-ip-addresses list should be retained
    author: Roxanne
    """
    def init(self):
        pass

    def __rebootAppliance(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Reboot Appliance %s" % app)
            sess.execute('reboot')
            session.waitForAppliancesToReboot([sess])
        time.sleep(30)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_app_web_proxy_with_reboot(self):
        self.local_app = self.drive_data['application'][3]
        self.systemVxoaAppWebProxyTemp()
        self.__rebootAppliance()
        self.checkProxyIPAddressEmpty()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)
        self.abortTraffic()

