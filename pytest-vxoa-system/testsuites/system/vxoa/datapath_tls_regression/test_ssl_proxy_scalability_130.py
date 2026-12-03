import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_scalability_130
]
class TestSSLProxyFunctional130(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45379:	Verify that SSL acceleration is successful with 10 active SSL sessions defined by the SaaS optimziation is established
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.configureSaasApplicationOpt = True
        self.application_name = "Dropbox"
        self.before()

    def before(self):
        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()

        self.step.genStep('Configure IPSec Tunnel between SP1 and SP2')
        self.tunnel_name = self.createIPSecTunnels()

        self.configRoute()
        self.configureInternalSubnet()
        self.configInternetTrafficSNAT()

    def test_ssl_proxy_scalability_130(self):
        #SSL_130
        self.step.genStep('Verify that SSL acceleration is successful with 10 active SSL sessions defined by the SaaS optimziation is established')
        self.configureSaasApplicationOpt = True
        self.setUpOptimizingSaaSServices()
        self.configureSaasCert(state = True)
        self.configSaasApp()
        self.application_name = "Dropbox"
        tga_eth1_ip = self.tga['datapath_ip']
        self.tga['datapath_ip'] = "dropbox.com"
        self.waitForFlowsCount(15)
        self.verify_flows()
        self.verifySslTraffic(["Yes", "Yes", "Yes", "Yes"])
        self.abortTraffic()

    def verify_flows(self):
        for i in range(10):
            self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443"' % self.tga['datapath_ip'])
            self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % self.tga['datapath_ip'].strip(), timeout=2)

        self.step.genInfo(self.tgb['tgsess'].execute("ps aux | grep openssl"))

        flows = self.fCli.getFlows(self.spsessions[0], ["443"])

        count_tunnel = 0
        for flow in flows['Flows']:
            if flow['tunnel'] in [self.tunnel_name]:
                count_tunnel += 1

        assert_true(count_tunnel == 10)

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        flows_ret = self.getFlowDetailRestByApplication(col=3, val=self.application_name, col2=27, val2=self.tunnel_name, other_app="no")
        count = 0
        for flow_data in flows_ret:
            if "Optimization" in list(flow_data['General'].keys()):
                json_data = flow_data['General']['Optimization']
            if "Optimization" in list(flow_data.keys()):
                json_data = flow_data['Optimization']['Optimization']

            self.step.genInfo(json_data)
            if 'TCP Acceleration Configured' in list(json_data.keys()):
                self.step.genInfo('%s,%s,%s,%s' % (
                    json_data['TCP Acceleration Configured'], json_data['TCP Acceleration Status'],
                    json_data['SSL Acceleration Configured'], json_data['SSL Acceleration Status']))
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                    'TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    count = count + 1
        assert_true(count == 10)

    def getFlowDetailRestByApplication(self, col=17, val='2401', col2=27, val2='', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and val2.lower() in str(x[col2]).lower()]
        details = {}
        flows_ret = []
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            flows_ret.append(details)

        return flows_ret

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



