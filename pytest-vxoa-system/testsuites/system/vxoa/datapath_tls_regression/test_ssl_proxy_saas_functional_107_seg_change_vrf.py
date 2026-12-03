import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
import base64

pytestmark = [
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.test_ssl_proxy_saas_functional_107_seg_change_vrf
]
class TestSSLSaaSProxyFunctional107SegChange(SystemVxoaSSLProxyTrafficTemp, SystemVxoaVRFTemp, TestCase):
    """
    Verification of SSL sessions for SaaS traffic without "decrypting the SSL traffic"
    test the scenario by changing seg from default to non default and verify again
    author: Daneswari
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default"]
        self.segs = [self.all_segments[0], self.all_segments[0]]
        self.ifaces = self.drive_data['lan_ifaces']
        #to run setup method present in SystemVxoaSSLProxyTrafficTemp class
        super(TestSSLSaaSProxyFunctional107SegChange,self).setUp()  #make sure it inherited object in parent class

    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.status_list = []
        self.configureSaasApplicationOpt = True
        self.application_name = "Office365"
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

        self.tunnel_name = self.createIPSecTunnels()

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

    def verifySSLFlow(self, seg):
        #ips = [self.tga['datapath_ip'], self.tgb['datapath_ip']]
        flows = self.fCli.getFlows(self.spsessions[0], ports=['443'])
        for flow in flows["Flows"]:
            #check source seg also
            if flow['tunnel'] == self.tunnel_name and flow['ip1'] == self.tgb['datapath_ip']:
                    return True
        return False

    def test_ssl_proxy_saas_functional_107_seg_change_vrf(self):
        #SSL_107
        self.step.genStep('Verification of SSL sessions for SaaS traffic without "decrypting the SSL traffic"')
        self.configureSaasApplicationOpt = True
        self.removeCertificates()
        self.setUpOptimizingSaaSServices()
        self.configOptMap()
        self.configureSaasCert(state = False)
        self.configSaasApp()
        self.waitForFlowsCount(10)
        self.check_flow_loops = 1
        self.is_test_r_command = False
        tga_eth1_ip = self.tga['datapath_ip']

        #default seg
        for app_index in range(2):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=False, zone_update=False,
                                               interfaces=self.ifaces,
                                               vrfs=self.default_list, zones=self.default_list,
                                               labels=self.all_lan_labels)
        time.sleep(10)
        self.tga['datapath_ip'] = "www.office.com"
        status_default_seg = self.systemVxoaSSLProxyTrafficTemp_Functional("Default")
        self.tga['datapath_ip'] = tga_eth1_ip
        assert_true(status_default_seg == 'FTTTTT')

        #non default  seg
        for app_index in range(2):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=False, zone_update=False,
                                               interfaces=self.ifaces,
                                               vrfs=self.segs, zones=self.default_list,
                                               labels=self.all_lan_labels)
        time.sleep(10)
        self.tga['datapath_ip'] = "www.office.com"
        status_nondefault_seg = self.systemVxoaSSLProxyTrafficTemp_Functional(self.segs[0])
        self.tga['datapath_ip'] =tga_eth1_ip
        assert_true(status_nondefault_seg == 'FTTTTT')

    def systemVxoaSSLProxyTrafficTemp_Functional(self, seg):
        self.tgb['tgsess'].execute("killall openssl")

        self.total_status_list = []

        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)

        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        for i in range(self.check_flow_loops):
            if self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                flow = True
                break
            else:
                self.step.genInfo("Terminate the openssl session on tgb and try again")
                output = self.tgb['tgsess'].execute('\003')
                time.sleep(2)
                output = self.tgb['tgsess'].execute('ps aux | grep openssl')
                self.step.genInfo(output)
                out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (
                self.tga['datapath_ip'].strip(), self.crt_file), timeout=5)

        if not flow:
            self.step.genInfo("There is wrong with flow")
            status = "F"
        else:
            status = "T"

        self.step.genStep('Either from client or from server terminate the SSL session.')
        # send control+c
        self.step.genInfo("Terminate the openssl session on tgb.")
        output_client_all = self.tgb['tgsess'].execute('\003')
        self.step.genInfo(output_client_all)

        self.step.genStep('Verify the SSL flows, memory and CPU usage.')
        for i in range(20):
            if not self.verifySSLFlow(seg):
                break
            else:
                time.sleep(2)

        if i > 15:
            self.step.genInfo("Flow didn't disappear in %d seconds" % (i * 2))
            status = status + "F"
        else:
            status = status + "T"

        self.step.genStep('Verify other options.')
        output = re.findall(r'TLS .*Handshake .*, ClientHello', output_client_all)
        self.step.genInfo(output)
        # assert_true(len(output) > 0)
        if len(output) == 0:
            self.step.genInfo("No ClientHello message")
            status = status + "F"
        else:
            status = status + "T"

        output = re.findall(r'TLS .*Handshake .*, ServerHello', output_client_all)
        self.step.genInfo(output)
        # assert_true(len(output) > 0)
        if len(output) == 0:
            self.step.genInfo("No ServerHello message")
            status = status + "F"
        else:
            status = status + "T"

        output = re.findall(r'TLS .*Handshake .*, Certificate', output_client_all)
        self.step.genInfo(output)
        if len(output) == 0:
            self.step.genInfo("No Certificate message")
            status = status + "F"
        else:
            status = status + "T"

        certificate_text = self.tgb['tgsess'].execute("cat %s" % self.crt_file)
        if not certificate_text in output_client_all:
            self.step.genInfo("No Certificate message")
            status = status + "F"
        else:
            status = status + "T"

        self.step.genInfo("Actual result: %s" %  status)
        return status

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByApplication(col=3, val='Office365', col2=27, val2=self.tunnel_name, other_app="no")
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
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                    'TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    return True
        return False


    def tearDown(self):
        try:
            #Revert deployment settings as setup.
            for app_index in range(2):
                self.update_deployment_profile_vrf(self.sps[app_index], label_update=False, zone_update=False,
                                                   interfaces=self.ifaces,
                                                   vrfs=self.segs, zones=self.default_list,
                                                   labels=self.all_lan_labels)
            self.step.genStep('Restore settings.')
            self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
            self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")

            self.step.genStep('Remove Optimization policy on both appliances.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
