import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_classify_only_absolute_uri
]
class TestWebProxyClassifyOnlyAbsoluteUri(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-44591: Web proxy: Classify only absolute URI
    Bug
    author: Roxanne
    """
    def init(self):
        self.localproxyhost = self.tgb['datapath_ip']
        self.local_app = self.drive_data['application'][3]

    def configPolicy(self):
        self.configACLPolicy()
        self.configOverlay()

    def sendTrafficThroughLocalProxyServer(self):
        self.step.genStep("Send http flow from tga2 to tgb, set chromium proxy on tga2")
        self.tga2['tgsess'].execute('export DISPLAY=:0.0')
        self.tga2['tgsess'].execute('nohup xvfb-run chromium-browser --proxy-server="http://%s:%s" --no-sandbox --disable-gpu %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
        self.step.genInfo('chromium-browser --proxy-server="http://%s:%s" --no-sandbox %s' % (self.localproxyhost, self.localproxyport, self.local_domain))

    def verifyFlow(self, exp_application, src_ip, dst_ip, port, sp, enableSnooping=True, useProxy=True):
        """
        Verify flow application is correctly by checking flow details.
        "Priority in Map", "Application"
        :param exp_application:
        :param exp_priority:
        :return:
        """
        detailsAll = self.getFlowDetailRestAll(src_ip, dst_ip, port, exp_application, sp)
        for details in detailsAll:
            if 'Priority in Map (ACL)' in details['General']['Route']:
                act_priority = details['General']['Route']['Priority in Map (ACL)']
            else:
                act_priority = details['General']['Route']['Priority in Map']

            self.step.genInfo(
                "Verify flow details-Priority in Map: Actual: %s, Expected: include 20000 or 200001." % act_priority)
            assert_true("20000" or "20001" in act_priority)

            act_detected = details['General']['Stats']['Web Proxy Detected']
            if enableSnooping and useProxy:
                self.step.genInfo(
                    "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
                assert_equal(act_detected, 'Yes')
            else:
                self.step.genInfo(
                    "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'No'))
                assert_equal(act_detected, 'No')

    def test_app_web_proxy_classify_only_absolute_uri(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.tb_para["TG5_DPIP"], self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.abortTraffic()