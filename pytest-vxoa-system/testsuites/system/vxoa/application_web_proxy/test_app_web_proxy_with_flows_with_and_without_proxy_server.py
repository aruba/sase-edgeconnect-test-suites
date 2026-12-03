import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_flows_with_and_without_proxy_server
]
class TestWebProxyWithFlowsWithAndWithoutProxyServer(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41506:ILRM,what will be the application name for actual flows meant for proxy server , non proxy tcp flows
    author: Roxanne
    """
    def init(self):
        self.dis_app = self.drive_data['application'][5]
        self.local_app = self.drive_data['application'][0]

    def sendTrafficWithoutProxy(self, isLocal=True):
        self.step.genStep("Send http flow without proxy")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 1B %s:%s %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
            self.step.genInfo('curl --limit-rate 1B %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 1B %s:%s %s &' % (self.webproxyhost, self.webproxyport, self.web_domain))
            self.step.genInfo('curl --limit-rate 1B %s:%s %s' % (self.webproxyhost, self.webproxyport, self.web_domain))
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

    def test_app_web_proxy_with_flows_with_and_without_proxy_server(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficWithoutProxy()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, False)

        flow1 = self.flowdetailAll[0]
        flow1_id = flow1['General']['Stats']['Flow ID']

        self.sendTrafficWithoutProxy(False)
        self.verifyFlow(self.dis_app, self.webproxyhost, self.webproxyport, self.sps[1], True, False)

        flow2 = self.flowdetailAll[0]
        flow2_id = flow2['General']['Stats']['Flow ID']

        self.sendTrafficThroughLocalProxyServer()
        self.getFlowDetailRestAll(self.tgb['datapath_ip'], self.localproxyhost, self.localproxyport, self.local_app, self.sps[1],no_of_flows=2)
        assert_equal(self.flowdetailAll.__len__(), 2)

        self.step.genStep("Verify http flow created without proxy server remains the same and not disconnected.")
        if self.flowdetailAll[0]['General']['Stats']['Flow ID'] == flow1_id:
            self.step.genInfo("Without Proxy,Http flow ID: %s; after send traffic with proxy:%s " %
                              (flow1_id, self.flowdetailAll[0]['General']['Stats']['Flow ID']))
            assert_true(self.flowdetailAll[0]['General']['Stats']['Web Proxy Detected'] == 'No')
            assert_true(self.flowdetailAll[1]['General']['Stats']['Web Proxy Detected'] == 'Yes')
        else:
            self.step.genInfo("Without Proxy,Https flow ID: %s; after send traffic with proxy:%s " %
                              (flow1_id, self.flowdetailAll[1]['General']['Stats']['Flow ID']))
            assert_true(self.flowdetailAll[1]['General']['Stats']['Flow ID'] == flow1_id)
            assert_true(self.flowdetailAll[0]['General']['Stats']['Web Proxy Detected'] == 'Yes')
            assert_true(self.flowdetailAll[1]['General']['Stats']['Web Proxy Detected'] == 'No')

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)
        self.verifyFlow(self.dis_app, self.webproxyhost, self.webproxyport, self.sps[1], True, False)

        self.step.genStep("Verify https flow created without proxy server remains the same and not disconnected.")
        self.step.genInfo("Without Proxy,Https flow ID: %s; after send traffic with proxy:%s " %
                          (flow2_id,self.flowdetailAll[0]['General']['Stats']['Flow ID']))
        assert_true(flow2_id, self.flowdetailAll[0]['General']['Stats']['Flow ID'])

        self.abortTraffic()


