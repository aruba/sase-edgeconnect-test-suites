import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
import base64

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_saas_negative_125
]
class TestSSLSaaSProxyFunctional125(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45374: Verify that SSL traffic is not optimized for SaaS traffic which do not traverse through the tunnel
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.configureSaasApplicationOpt = True
        self.before()

    def before(self):
        self.add_Apply_Overlay()

        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()
        self.configRoute()

    def configRoute(self):
        self.spsessions[1].execute('route-map map1 10 comment ""')
        self.spsessions[1].execute('route-map map1 10 match matchstr application:Dropbox*')
        self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.getTunnelByOverlay(self.spsessions[1], "Passthrough_MPLS_%s" % self.ol))

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app Dropbox* dscp any vlan any')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def verifySSLFlow(self):
        ips = [self.tga['datapath_ip'], self.tgb['datapath_ip']]
        flows = self.fCli.getFlows(self.spsessions[0], ports=['443'])
        for flow in flows["Flows"]:
            if flow['tunnel'] == self.tunnel_name:
                return True
        return False

    def test_ssl_proxy_saas_negative_125(self):
        #SSL_108
        self.step.genStep('Verification of SSL session for SaaS traffic with "decrypting the SSL traffic"')
        self.configureSaasApplicationOpt = True
        self.setUpOptimizingSaaSServices()
        self.configOptMap()
        self.configureSaasCert(state = True)
        self.configSaasApp()
        self.check_flow_loops = 1
        self.is_test_r_command = False
        self.application_name = "Dropbox"
        tga_eth1_ip = self.tga['datapath_ip']
        self.tga['datapath_ip'] = "dropbox.com"
        status = self.systemVxoaSSLProxyTrafficTemp_Functional()
        self.tga['datapath_ip'] = tga_eth1_ip

    def systemVxoaSSLProxyTrafficTemp_Functional(self):
        self.tgb['tgsess'].execute("killall openssl")

        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg"' % self.tga['datapath_ip'])
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg ' % self.tga['datapath_ip'].strip(), timeout=2)

        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        for i in range(self.check_flow_loops):
            if self.verifySslTraffic(['No', 'No', 'Yes', 'No']):
                flow = True
                break
            else:
                self.step.genInfo("Terminate the openssl session on tgb and try again")
                output = self.tgb['tgsess'].execute('\003')
                time.sleep(2)
                output = self.tgb['tgsess'].execute('ps aux | grep openssl')
                self.step.genInfo(output)
                out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg' % self.tga['datapath_ip'].strip(), timeout=5)

        assert_true(flow, "There is wrong with flow.")

        self.step.genStep('Either from client or from server terminate the SSL session.')
        # send control+c
        self.step.genInfo("Terminate the openssl session on tgb.")
        output_client_all = self.tgb['tgsess'].execute('\003')
        self.step.genInfo(output_client_all)

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByApplication(col=3, val='Dropbox', other_app="yes")
        if json_data != {}:
            if "Optimization" in list(json_data['General'].keys()):
                json_data = json_data['General']['Optimization']
            if "Optimization" in list(json_data.keys()):
                json_data = json_data['Optimization']['Optimization']
            self.step.genInfo(json_data)
            if 'TCP Acceleration Configured' in list(json_data.keys()):
                self.step.genInfo('%s,%s,%s,%s' % (
                    json_data['TCP Acceleration Configured'], json_data['TCP Acceleration Status'],
                    json_data['SSL Acceleration Configured'], json_data['SSL Acceleration Status']))
                if json_data['Map Name'] == 'map1' and json_data['Priority in Map'] == '10' \
                        and json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                    'TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    return True
        return False

