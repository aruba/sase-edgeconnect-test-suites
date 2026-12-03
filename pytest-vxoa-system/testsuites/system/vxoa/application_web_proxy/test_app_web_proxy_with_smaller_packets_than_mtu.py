import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_smaller_packets_than_mtu
]
class TestWebProxyWithSmallerPacketsThanMTU(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41519:ILRM,send small data packets
    author: Roxanne
    """
    def init(self):
        self.tcp_mss = '500'
        self.mtu = '700'

    def configPolicy(self):
        self.configACLPolicy()
        self.configOverlay()
        self.configTcpMss(self.tcp_mss)
        self.configMTU(self.mtu)

    def after(self):
        self.tcp_mss = "9000"
        self.mtu = '1500'
        self.configTcpMss(self.tcp_mss)
        self.configMTU(self.mtu)

    def configTcpMss(self, tcp_mss):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Config Maximum TCP MSS on appliance %s with value: %s.' % (app, tcp_mss))
            sess.execute("system max-tcp-mss %s" % tcp_mss)

    def configMTU(self, mtu):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Configure MTU for wan0 and lan0 on appliance %s' % app)
            sess.execute("interface wan0 mtu %s" % mtu)
            sess.execute("interface lan0 mtu %s" % mtu)

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -r 0-499 -x %s:%s %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
            self.step.genInfo('curl --limit-rate 10B -r 0-499 -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -r 0-499 -x %s:%s %s &' % (self.webproxyhost, self.webproxyport, self.web_domain))
            self.step.genInfo('curl --limit-rate 10B -r 0-499 -x %s:%s %s' % (self.webproxyhost, self.webproxyport, self.web_domain))
        time.sleep(3)

    def test_app_web_proxy_with_smaller_packets_than_mtu(self):
        self.local_app = self.drive_data['application'][0]
        self.systemVxoaAppWebProxyTemp()

