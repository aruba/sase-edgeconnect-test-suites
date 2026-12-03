import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_functional_multi_sessions_114
]
class TestSSLProxyFunctionalMultiSessions114(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45363: Verification of multiple SSL sessions between client and server through appliances with "GRE" Tunnel for SaaS optimization
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.application_name = "Dropbox"
        self.configureSaasApplicationOpt = True
        self.before()

    def before(self):
        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()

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
        os.system("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))
        self.tgb['tgsess'].execute(
            "sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

        if upload_cert:
            self.step.genInfo('Upload certificate files to appliances')
            self.installSslCertificates()

    def test_ssl_proxy_functional_multi_sessions_114(self):
        # SSL_114
        self.step.genStep('Verification of multiple SSL sessions between client and server through appliances with "GRE" Tunnel for SaaS optimization')
        self.step.genStep('Configure IPSec Tunnel between SP1 and SP2')
        for session in self.spsessions:
            session.execute("system ssl-ipsec-override enable")
        self.tunnelName = [self.createIPSecTunnels(mode="gre")]
        self.isSaaSOptimization = True
        self.configureSaasApplicationOpt = True
        self.setUpOptimizingSaaSServices()
        self.configureInternalSubnet()
        self.configInternetTrafficSNAT()
        self.configureSaasCert(state=True)
        self.configSaasApp()
        self.check_flow_loops = 1
        self.is_test_r_command = False
        self.crt_file = ""
        tga_eth1_ip = self.tga['datapath_ip']
        self.tga['datapath_ip'] = "dropbox.com"
        self.waitForFlowsCount(15)
        self.configRoute()
        status = self.systemVxoaSSLProxyTrafficTemp_Functional_Multi_Sessions()
        self.tga['datapath_ip'] = tga_eth1_ip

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
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data['TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data['SSL Acceleration Status'] == exp_data[3]:
                    return True
        return False

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app %s* dscp any vlan any' % self.application_name)
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
            sess.execute('opt-map map1 20 match protocol ip any-ipv4 any-ipv4 app %s* dscp any vlan any' % self.application_name)
            sess.execute('opt-map map1 20 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)



