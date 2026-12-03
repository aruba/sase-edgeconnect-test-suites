import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_boost
]
class TestWebProxyWithBoost(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41536:ILRM,Check interaction with accelerated flows
    author: Roxanne
    """
    def init(self):
        self.local_app = self.drive_data['application'][3]
        pass

    def configPolicy(self):
        self.configACLPolicy()
        self.enableBoostLicense()
        self.configOverlay()
        #self.configRoutePolicy()

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with boost license and apply it to appliances." % self.overlay_name)
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "boostTraffic": True,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []},
                "overlayFallbackOption": "1"
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

    def enableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Enable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost bandwidth 500')
            sess.execute('system eclicense boost enable')

    def disableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Disable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost disable')

    def after(self):
        self.disableBoostLicense()

    def test_app_web_proxy_with_boost(self):
        self.systemVxoaAppWebProxyTemp()

