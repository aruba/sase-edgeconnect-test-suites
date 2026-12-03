import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_negative_121
]
class TestSSLProxyNegative121(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45370: Verification of SSL session when the certificate is replaced during active session
    author: ytan
    """
    def init(self):
        self.test_type = "Negative"
        self.generate_certificate_command = ""
        self.status_list = []
        #For saas testing, this must set to true
        self.configureSaasApplicationOpt = False
        self.before()

    def before(self):
        if self.configureSaasApplicationOpt:
            self.tunnel_name = self.createIPSecTunnels()

            self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
            # Default TCP acce and SSL acce is enable.
            self.configOptMapSAAS()
            self.configRoute()
            self.configureInternalSubnet()
            self.configInternetTrafficSNAT()
        else:
            self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
            #Default TCP acce and SSL acce is enable.
            self.configOptMap()

            self.step.genStep('Configure IPSec Tunnel between SP1 and SP2')
            self.tunnelName = self.createIPSecTunnels()

    def prepareCertificate(self, upload_cert = True):
        self.step.genStep('Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.')
        self.tga['tgsess'].execute("mkdir %s" % self.ssl_dir)
        self.tga['tgsess'].execute("cd %s" % self.ssl_dir)
        self.tga['tgsess'].execute("rm -rf *")
        #                          "openssl req -x509 -sha -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem"
        self.tga['tgsess'].execute('%s -subj "/C=US/ST=CA/O=Ecorg Systems/CN=server-tga/emailAddress=<redacted-email>"' % self.generate_certificate_command)
        if self.passphrase != "":
            self.tga['tgsess'].execute(self.passphrase)
            self.tga['tgsess'].execute(self.passphrase)

        self.tga['tgsess'].execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo('Copy certificate file to local directory and tgb')
        os.system("sshpass -p %s scp root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))
        self.tgb['tgsess'].execute(
            "sshpass -p %s scp root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

        if upload_cert:
            self.step.genInfo('Upload certificate files to appliances')
            self.installSslCertificates()

    def verify_Flows(self, expected = ['Yes', 'Yes', 'Yes', 'Yes']):
        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        for i in range(self.check_flow_loops):
            if self.verifySslTraffic(expected):
                flow = True
                break
            else:
                self.step.genInfo("Terminate the openssl session on tgb and try again")
                output = self.tgb['tgsess'].execute('\003')
                time.sleep(2)
                output = self.tgb['tgsess'].execute('ps aux | grep openssl')
                self.step.genInfo(output)
                self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=5)
        return flow

    def test_ssl_proxy_negative_121(self):
        # SSL_121
        self.step.genStep('Verification of SSL session when the certificate is replaced during active session')
        self.generate_certificate_command = "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.prepareCertificate(upload_cert = False)
        self.step.genStep('Backup certificate files.')
        os.system("cp /tmp/key.pem /tmp/key_2.pem")
        os.system("cp /tmp/csr.pem /tmp/csr_2.pem")

        self.generate_certificate_command = "openssl req -x509 -md5 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.prepareCertificate()
        self.abortTraffic()
        self.startTraffic()
        self.check_flow_loops = 5
        assert_true(self.verify_Flows())
        self.step.genStep('Replace certificate during active session')
        self.crt_file = 'csr_2.pem'
        self.key_file = 'key_2.pem'
        self.installSslCertificates()
        assert_true(self.verify_Flows())
        self.abortTraffic()

    def verifySslTrafficSAAS(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByApplication(col=3, val=self.application_name, col2=27,
                                                        val2=self.tunnel_name, other_app="no")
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
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data['TCP Acceleration Status'] == \
                        exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    return True
        return False

    def configOptMapSAAS(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app Office365 dscp any vlan any')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

