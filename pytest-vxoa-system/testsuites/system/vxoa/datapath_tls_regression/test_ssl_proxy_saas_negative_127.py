import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
import base64

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_saas_negative_127
]
class TestSSLSaaSProxyFunctional127(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45376: Verify the SSL traffic for "SaaS optimization" when the corresponding webservice is not enabled for optimization on the appliances.
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.status_list = []
        self.configureSaasApplicationOpt = True
        self.application_name = "Dropbox"
        self.before()

    def before(self):
        #Create acl on both appliance: Match everything
        #Create overlay: overlay_1.png
        #Configure appliance spa. remvoe lan1, set wan1 with Stateful+SNAT
        #Configure opt with tcp and ssl acc
        #Configure route policy on spb route Office365 to overlay
        #Configure Saas Enable, Build-in Cerf, Office365 selected
        #Configure wanem2 post route and port forward
        #Send traffic on tgb: openssl s_client -connect aria.microsoft.com:443 -msg

        self.createIPSecTunnels()

        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()
        self.configRoute()
        self.configureInternalSubnet()
        self.configInternetTrafficSNAT()

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any' % self.application_name)
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def verifySSLFlow(self):
        ips = [self.tga['datapath_ip'], self.tgb['datapath_ip']]
        flows = self.fCli.getFlows(self.spsessions[0], ports=['443'])
        for flow in flows["Flows"]:
            if flow['tunnel'] == self.tunnel_name:
                return True
        return False

    def test_ssl_proxy_saas_negative_127(self):
        #SSL_127
        self.step.genStep('Verify the SSL traffic for "SaaS optimization" when the corresponding webservice is not enabled for optimization on the appliances.')
        self.configureSaasApplicationOpt = True
        self.setUpOptimizingSaaSServices()

        self.configureSaasCert(state = True)
        self.configSaasApp()
        self.waitForFlowsCount(10)
        self.check_flow_loops = 1
        self.is_test_r_command = False

        tga_eth1_ip = self.tga['datapath_ip']
        self.tga['datapath_ip'] = "dropbox.com"
        status = self.systemVxoaSSLProxyTrafficTemp_Functional()
        self.tga['datapath_ip'] = tga_eth1_ip

    def systemVxoaSSLProxyTrafficTemp_Functional(self):
        self.tgb['tgsess'].execute("killall openssl")

        self.total_status_list = []

        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg' % self.tga['datapath_ip'].strip(), timeout=2)

        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        for i in range(self.check_flow_loops):
            if self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'No']):
                flow = True
                break
            else:
                self.step.genInfo("Terminate the openssl session on tgb and try again")
                output = self.tgb['tgsess'].execute('\003')
                time.sleep(2)
                output = self.tgb['tgsess'].execute('ps aux | grep openssl')
                self.step.genInfo(output)
                out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg' % self.tga['datapath_ip'].strip(), timeout=1)

        assert_true(self.verifySSLFlow())

        if self.is_test_r_command:
            self.step.genStep('From the Client initiate a renegotiation with "R" command and verify the session state.')
            output = self.tgb['tgsess'].execute('R', timeout=5)
            self.step.genInfo(output)
            if not self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                self.step.genInfo("There is wrong with client R")
                status = status + "F"
            else:
                status = status + "T"

        self.step.genStep('Either from client or from server terminate the SSL session.')
        # send control+c
        self.step.genInfo("Terminate the openssl session on tgb.")
        output_client_all = self.tgb['tgsess'].execute('\003')
        self.step.genInfo(output_client_all)

    def optionOffice365(self, allCloudRes, app):
        self.step.genStep('Using Rest API to option Dropbox in optimization table')
        countFlag = 0
        for appNum in allCloudRes['application']:
            if "Office365" in allCloudRes['application'][appNum]['app_name']:
                json_data = {"num_pings": allCloudRes['num_pings'],
                             "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                              "self": allCloudRes['application'][appNum]['self'],
                                              "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                              "enabled": True,
                                              "app_name": allCloudRes['application'][appNum]['app_name'], "ports": "",
                                              "client_enabled": True,
                                              "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                              "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                             "rtt_interval": allCloudRes['rtt_interval'],
                             "enable": True,
                             "user_modifed": allCloudRes['user_modifed']
                             }
                res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, app)
                assert_equal(res, "Successfully applied SaaS Optimization changes")
                countFlag = 1
        if countFlag == 0:
            assert_true(False, "Couldn't find Office365 in the optimization table")


    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByApplication(col=3, val=self.application_name, col2=27, val2=self.tunnel_name, other_app="no")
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

