import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_without_license
]
class TestWebProxyWithoutLicense(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41515:ILRM,check flows without license
    author: Roxanne
    """
    def init(self):
        pass

    def before(self):
        self.enableHttpSnooping()
        self.disableBoostLicense()

    def disableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Disable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost disable')

    def test_app_web_proxy_without_license(self):
        self.local_app = self.drive_data['application'][0]
        self.systemVxoaAppWebProxyTemp()

