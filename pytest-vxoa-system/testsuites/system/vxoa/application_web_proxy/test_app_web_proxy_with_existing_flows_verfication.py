import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_existing_flows_verification
]
class TestWebProxyWithExistingFLowVerification(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41502:ILRM,what happens to existing flows after proxy configuration
    author: Roxanne
    """
    def init(self):
        self.dis_app = self.drive_data['application'][2]
        self.local_app = self.drive_data['application'][0]
        
    def before(self):
        self.enableHttpSnooping(False)

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 1B -x %s:%s %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
            self.step.genInfo('curl --limit-rate 1B -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 1B -x %s:%s %s &' % (self.webproxyhost, self.webproxyport, self.web_domain))
            self.step.genInfo('curl --limit-rate 1B -x %s:%s %s' % (self.webproxyhost, self.webproxyport, self.web_domain))
        time.sleep(3)

    def verifyFlow(self, exp_application, dst_ip, port, sp, enableSnooping=True, useProxy=True):
        """
        Verify flow application is correctly by checking flow details.
        "Priority in Map", "Application"
        :param exp_application:
        :param exp_priority:
        :return:
        """

        detailsAll = self.getFlowDetailRestAll(self.tgb['datapath_ip'], dst_ip, port, exp_application, sp)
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

    def test_app_web_proxy_with_existing_flows_verification(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], False, True)
        flow1 = self.flowdetailAll[0]
        flow1_id = flow1['General']['Stats']['Flow ID']
        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.dis_app, self.webproxyhost, self.webproxyport, self.sps[1], False, True)
        flow2 = self.flowdetailAll[0]
        flow2_id = flow2['General']['Stats']['Flow ID']

        self.enableHttpSnooping()
        self.sendTrafficThroughLocalProxyServer()
        time.sleep(120)
        self.getFlowDetailRestAll(self.tgb['datapath_ip'], self.localproxyhost, self.localproxyport, self.local_app,
                                  self.sps[1],no_of_flows=2)
        assert_equal(self.flowdetailAll.__len__(), 2)

        self.step.genStep("Verify http flow created before enabling http snooping remains the same and not disconnected")
        if self.flowdetailAll[0]['General']['Stats']['Flow ID'] == flow1_id:
            self.step.genInfo("Before enable http snooping, Http flow ID: %s; after disable http snooping:%s" %
                              (flow1_id, self.flowdetailAll[0]['General']['Stats']['Flow ID']))
            assert_true(self.flowdetailAll[0]['General']['Stats']['Web Proxy Detected'] == 'No')
            assert_true(self.flowdetailAll[1]['General']['Stats']['Web Proxy Detected'] == 'Yes')
        else:
            self.step.genInfo("Before enable http snooping, Http flow ID: %s; after disable http snooping:%s" %
                              (flow1_id, self.flowdetailAll[1]['General']['Stats']['Flow ID']))
            assert_true(self.flowdetailAll[1]['General']['Stats']['Flow ID'] == flow1_id)
            assert_true(self.flowdetailAll[0]['General']['Stats']['Web Proxy Detected'] == 'Yes')
            assert_true(self.flowdetailAll[1]['General']['Stats']['Web Proxy Detected'] == 'No')

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)
        self.verifyFlow(self.dis_app, self.webproxyhost, self.webproxyport, self.sps[1], False, True)

        self.step.genStep("Verify http flow created before enabling http snooping remains the same and not disconnected")
        self.step.genInfo("Before enable http snooping, Http flow ID: %s; after disable http snooping:%s" %
                          (flow2_id, self.flowdetailAll[0]['General']['Stats']['Flow ID']))
        assert_equal(flow2_id, self.flowdetailAll[0]['General']['Stats']['Flow ID'])

        self.abortTraffic()

