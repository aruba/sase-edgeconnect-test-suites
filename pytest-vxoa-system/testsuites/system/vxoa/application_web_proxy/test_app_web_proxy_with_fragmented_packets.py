import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_fragmented_packets
]
class TestWebProxyWithFragmentedPackets(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41520:ILRM,send fragmented packets
    author: Roxanne
    """
    def init(self):
        self.mtu = '300'
        self.local_app = self.drive_data['application'][0]

    def configPolicy(self):
        self.configACLPolicy()
        self.configOverlay()
        #self.configRoutePolicy()
        self.configureTgMTU(self.mtu)
        self.configureWanemMTU(self.mtu)

    def configureTgMTU(self, mtu):
        self.step.genStep("Config TG MTU")
        self.step.genInfo("Set TGA MTU: %s" % mtu)
        self.tga['tgsess'].execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)
        self.step.genInfo("Set TGB MTU: %s" % mtu)
        self.tgb['tgsess'].execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)

    def configureWanemMTU(self, mtu):
        self.wanemsession.execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)

    def after(self):
        self.mtu = '1500'
        self.configureTgMTU(self.mtu)
        self.configureWanemMTU(self.mtu)

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl  --limit-rate 10B -r 0-499 -x %s:%s %s &' % (self.localproxyhost, self.localproxyport, self.local_domain))
            self.step.genInfo('curl --limit-rate 10B -r 0-499 -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -r 0-499 -x %s:%s %s &' % (self.webproxyhost, self.webproxyport, self.web_domain))
            self.step.genInfo('curl --limit-rate 10B -r 0-499 -x %s:%s %s' % (self.webproxyhost, self.webproxyport, self.web_domain))
        time.sleep(3)

    def test_app_web_proxy_with_fragmented_packets(self):
        self.systemVxoaAppWebProxyTemp()

