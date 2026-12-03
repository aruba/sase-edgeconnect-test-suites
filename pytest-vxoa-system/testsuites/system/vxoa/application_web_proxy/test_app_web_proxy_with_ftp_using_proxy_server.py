import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_ftp_using_proxy_server
]
class TestWebProxyWithFTPUsingProxyServer(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41507:ILRM,check application names for non-http flows like ftp
    author: Roxanne
    """
    def init(self):
        self.local_domain = self.drive_data['domain'][4]
        self.localproxyport = "3128"
        self.local_app = "Clients-google"
        self.filename = "webproxyfile.pcap"

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup lftp -e "set ftp:proxy http://%s:%s;set ftp:use-hftp no;set xfer:clobber on;set -a;open %s;get %s;quit" -u anonymous,guest -d &' % (self.localproxyhost, self.localproxyport, self.local_domain, self.filename))
            self.step.genInfo('lftp -e "set ftp:proxy http://%s:%s;set ftp:use-hftp no;set xfer:clobber on;set -a;open %s;get %s;quit" -u anonymous,guest -d' % (self.localproxyhost, self.localproxyport, self.local_domain, self.filename))
        time.sleep(3)

    def test_app_web_proxy_with_ftp_using_proxy_server(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.startProxyStatus()
        #send ftp
        # curl ftp://<redacted-ip>/pub/webproxyfile.pcap can get response without any policy configured
        self.sendTrafficThroughLocalProxyServer()
        if self.beyond819:
            self.local_app = "Http"
        time.sleep(50)
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[0], True, True)
        self.abortTraffic()

    def startProxyStatus(self):
        self.tga['tgsess'].execute("service squid stop")
        time.sleep(5)
        self.tga['tgsess'].execute("service squid start")

