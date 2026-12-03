import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_functional_105
]
class TestSSLProxyFunctional105(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45354: Verification of SSL sessios with ceritificates generated with "passphrases"
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.status_list = []
        self.configureSaasApplicationOpt = False
        self.before()

    def before(self):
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

    def test_ssl_proxy_functional_105(self):
        # SSL_105
        self.step.genStep('Verification of SSL sessios with ceritificates generated with "passphrases"')
        self.generate_certificate_command = 'openssl req -x509 -sha -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem'
        self.passphrase = lab_credentials.get('ssl_key_passphrase')
        self.prepareCertificate()
        status = self.systemVxoaSSLProxyTrafficTemp_Functional()
        assert_true(status, "TTTTTT")


