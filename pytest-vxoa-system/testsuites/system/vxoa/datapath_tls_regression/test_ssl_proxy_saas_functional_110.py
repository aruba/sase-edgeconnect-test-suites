import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
import base64
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_saas_functional_110
]
class TestSSLSaaSProxyFunctional110(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45359: Verification of SSL session for SaaS traffic with CA certificate
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = "openssl req -x509 -md5 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.crt_file = "/tmp/" + self.crt_file
        self.key_file = "/tmp/" + self.key_file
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

        self.tunnel_name = self.createIPSecTunnels()

        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()
        self.configRoute()
        self.configureInternalSubnet()
        self.configInternetTrafficSNAT()
        self.prepareCertificate()

    def prepareCertificate(self, upload_cert=True):
        self.step.genStep('Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.')
        self.tga['tgsess'].execute("mkdir %s" % self.ssl_dir)
        self.tga['tgsess'].execute("cd %s" % self.ssl_dir)
        self.tga['tgsess'].execute("rm -rf *")
        #                          "openssl req -x509 -sha -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem"
        self.tga['tgsess'].execute('%s -subj "/C=US/ST=CA/O=Ecorg Systems/CN=server-tga/emailAddress=<redacted-email>"' % self.generate_certificate_command)

        self.tga['tgsess'].execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo('Copy certificate file to local directory')
        os.system("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app %s* dscp any vlan any' % self.application_name)
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def verifySSLFlow(self):
        ips = [self.tga['datapath_ip'], self.tgb['datapath_ip']]
        flows = self.fCli.getFlows(self.spsessions[0], ports=['443'])
        for flow in flows["Flows"]:
            if flow['tunnel'] == self.tunnel_name:
                return True
        return False

    def test_ssl_proxy_saas_functional_110(self):
        # SSL_110
        self.step.genStep('Verification of SSL session for SaaS traffic with CA certificate')
        self.configureSaasApplicationOpt = True
        self.setUpOptimizingSaaSServices()
        self.configOptMap()
        self.passphrase = lab_credentials.get('ssl_key_passphrase')
        self.uploadAndReplaceSslCertificates()
        self.configSaasApp()
        self.check_flow_loops = 1
        self.is_test_r_command = False
        self.application_name = "Dropbox"
        tga_eth1_ip = self.tga['datapath_ip']
        self.tga['datapath_ip'] = "dropbox.com"
        status = self.systemVxoaSSLProxyTrafficTemp_Functional()
        self.tga['datapath_ip'] = tga_eth1_ip
        assert_true(status == 'TTTTTT')

    def systemVxoaSSLProxyTrafficTemp_Functional(self):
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

        # assert_true(flow, "There is wrong with flow.")
        # assert_true(self.verifySSLFlow())
        if not flow:
            self.step.genInfo("There is wrong with flow")
            status = "F"
        else:
            status = "T"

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

        self.step.genStep('Verify the SSL flows, memory and CPU usage.')
        for i in range(20):
            if not self.verifySSLFlow():
                break
            else:
                time.sleep(2)
        # assert_true(i < 15, "Flow didn't disappear in %d seconds" % i * 2)
        if i > 15:
            self.step.genInfo("Flow didn't disappear in %d seconds" % i * 2)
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
        # assert_true(len(output) > 0)
        if len(output) == 0:
            self.step.genInfo("No Certificate message")
            status = status + "F"
        else:
            status = status + "T"

        certificate_text = self.tgb['tgsess'].execute("cat %s" % self.crt_file)
        # assert_true(certificate_text in output_client_all)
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
        json_data = self.getFlowDetailRestByApplication(col=3, val='Dropbox', col2=27, val2=self.tunnel_name, other_app="no")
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

