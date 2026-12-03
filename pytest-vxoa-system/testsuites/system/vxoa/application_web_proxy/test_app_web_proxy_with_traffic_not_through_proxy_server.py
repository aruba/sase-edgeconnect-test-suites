import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_traffic_not_through_proxy_server
]
class TestWebProxyWithTrafficNotThroughProxyServer(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41541:ILRM,check classification for non proxy http and https flows
    author: Roxanne
    """
    def init(self):
        self.httpsport = '443'
        self.httpport = '80'
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))

    def sendTrafficThroughNotThroughProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow not through proxy server")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B  %s &' % self.local_domain)
            self.step.genInfo('curl --limit-rate 10B %s' % self.local_domain)
            # command: 'curl www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B  %s &' % self.web_domain)
            self.step.genInfo('curl --limit-rate 10B %s' % self.web_domain)
        time.sleep(3)

    def test_app_web_proxy_with_traffic_not_through_proxy_server(self):
        self.systemVxoaAppWebProxyTemp()

        # http flow
        self.app = self.drive_data['application'][3]
        self.configTGBRoute()
        self.clearFlows()
        self.sendTrafficThroughNotThroughProxyServer()
        self.verifyFlowByPort(self.app, self.httpport, self.sps[1])
        self.abortTraffic()

        # https flow
        if self.beyond8300:
            self.app = "Https"
        else:
            self.app = self.drive_data['application'][1]

        #self.restoreTGBRoute()
        self.clearFlows()
        self.sendTrafficThroughNotThroughProxyServer(False)
        self.verifyFlowByPort(self.app, self.httpsport, self.sps[1])
        self.abortTraffic()

    def after(self):
        self.restoreTGBRoute()

    def verifyFlowByPort(self, exp_application, port, sp):
        details = self.getFlowDetailRestByPort(self.tgb['datapath_ip'], port, exp_application, sp)
        if 'Priority in Map (ACL)' in details['General']['Route']:
            act_priority = details['General']['Route']['Priority in Map (ACL)']
        else:
            act_priority = details['General']['Route']['Priority in Map']

        self.step.genInfo(
            "Verify flow details-Priority in Map: Actual: %s, Expected: include 20000 or 200001." % act_priority)
        assert_true("20000" or "20001" in act_priority)

        act_detected = details['General']['Stats']['Web Proxy Detected']
        self.step.genInfo("Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'No'))
        assert_equal(act_detected, 'No')

    def getFlowDetailRestByPort(self, src_ip, port, app, sp):
        self.step.genStep("Get flow details(src: %s, port: %s, app: %s)." % (src_ip, port, app))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == x[9] and app == x[3]][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def configTGBRoute(self):
        self.tgb['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0499') + " dev eth0"))
        domain1 = "gull.sourceforge.net"
        response1 = self.tgb['tgsess'].execute("ping %s -c 4" % domain1)
        self.local_domain_ip = re.findall(r'PING .* \((.*)\) 56', response1)[0]
        self.step.genInfo("local domain ip: %s" % self.local_domain_ip)
        self.tgb['tgsess'].execute(("ip route add %s via " + lab_credentials.get('ip_1356') + " dev eth1") % self.local_domain_ip)

        domain2 = "www.runoob.com"
        response2 = self.tgb['tgsess'].execute("ping %s -c 4" % domain2, timeout=5)
        self.web_domain_ip = re.findall(r'PING .* \((.*)\) 56', response2)[0]
        self.step.genInfo("web domain ip: %s" % self.web_domain_ip)
        self.tgb['tgsess'].execute(("ip route add %s via " + lab_credentials.get('ip_1356') + " dev eth1") % self.web_domain_ip)

    def restoreTGBRoute(self):
        self.tgb['tgsess'].execute(("ip route delete %s via " + lab_credentials.get('ip_1356') + " dev eth1") % self.local_domain_ip)
        self.tgb['tgsess'].execute(("ip route delete %s via " + lab_credentials.get('ip_1356') + " dev eth1") % self.web_domain_ip)
