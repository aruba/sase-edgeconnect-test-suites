import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_negative_123,
    pytest.mark.skip()
]
class TestSSLProxyNegative123(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45372: Verification that SSL traffic is not optimized if a corresponding certificate is missing in the appliances.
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
        self.step.genInfo('Copy certificate file to local directory')
        os.system("sshpass -p %s scp root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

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

    def startTraffic(self):
        self.total_status_list = []

        if self.isSaaSOptimization:
            self.setUpOptimizingSaaSServices()

        status = ""
        self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server -cert %s -key %s -accept 443 -msg"' % (self.crt_file, self.key_file))
        output_server = self.tga['tgsess'].execute("openssl s_server -verify 1 -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file), timeout=5)
        if self.passphrase != '':
            self.tga['tgsess'].execute(self.passphrase)

        self.step.genInfo(output_server)

        time.sleep(5)
        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
        out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=50)
        self.step.genInfo(out_client)

    def test_ssl_proxy_negative_123(self):
        # SSL_123
        self.step.genStep('Verification that SSL traffic is not optimized if a corresponding certificate is missing in the appliances.')
        self.generate_certificate_command = "openssl req -x509 -sha384 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.step.genStep("On tgb, generate another certificate file to use")
        self.step.genInfo('%s -subj "/C=US1/ST=CA1/O=Ecorg Systems1/CN=server-tga1/emailAddress=<redacted-email>"' % self.generate_certificate_command)
        self.tgb['tgsess'].execute("rm -rf *.pem")
        self.tgb['tgsess'].execute('%s -subj "/C=US/ST=CA/O=Ecorg Systems1/CN=server-tga1/emailAddress=<redacted-email>"' % self.generate_certificate_command)
        self.step.genInfo(self.tgb['tgsess'].execute("ls -l *.pem"))

        self.step.genStep("On tga, generate certificate file to use on spa/spb")
        self.generate_certificate_command = "openssl req -x509 -sha384 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.prepareCertificate()
        self.abortTraffic()
        self.startTraffic()
        self.check_flow_loops = 5
        assert_true(self.verify_Flows(expected = ['Yes', 'Yes', 'Yes', 'No']))
        self.abortTraffic()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.tga['tgsess'].execute("killall openssl")
            self.tgb['tgsess'].execute("killall openssl")
            for sess in self.spsessions:
                output = sess.execute("tunbug 7280")
                if "Blacklist add new SSL" in output:
                    sess.execute("reboot noconfirm")
                    session.waitForAppliancesToReboot([sess])

            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

