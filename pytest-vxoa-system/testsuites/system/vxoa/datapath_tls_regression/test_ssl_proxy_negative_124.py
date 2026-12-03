import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_negative_124
]
class TestSSLProxyNegative124(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45373: Verify that SSL traffic is not optimized if the corresponding certificate is available in only on of the appliance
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

    def installSslCertificates(self):
        self.step.genStep('Add SSL Certificates: %s, %s on only one appliances.' % (self.crt_file, self.key_file))
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.encode64File("/tmp/" + self.crt_file)
        json_data['isPfxCert'] = 'false'
        json_data['keyData'] = self.encode64File("/tmp/" + self.key_file)
        json_data['keyPassPhrase'] = self.passphrase
        self.step.genInfo('Json data: %s' % json_data)
        for app in ['no']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Post the ssl certs data by appliance %s API.' % appName)
            resData = appliancePost(RestURL.SSLCERTS_Data, json_data, app)
            assert_equal(resData['value'], "Action set successful.")

            self.step.genInfo('Post the ssl certs by appliance %s API.' % appName)
            # {"config": {"host": {"Unique key that identify the cert": {"cert": "","key": ""}}}}
            json_data_ssl = {"config": {"host": {resData['results'][11]['id']: {"cert": resData['results'][0]['cert'],
                                                                                "key": resData['results'][1]['key']}}}}
            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePost(RestURL.SSLCERTS, json_data_ssl, app)
            assert_equal(resRes['value'], "Set successful.")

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

    def test_ssl_proxy_negative_124(self):
        # SSL_124
        self.step.genStep('Verify that SSL traffic is not optimized if the corresponding certificate is available in only on of the appliance.')
        self.step.genStep("On tga, generate certificate file to use on spa/spb and tga")
        self.generate_certificate_command = "openssl req -x509 -sha384 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.prepareCertificate()
        self.abortTraffic()
        self.startTraffic()
        self.check_flow_loops = 5
        assert_true(self.verify_Flows(expected = ['Yes', 'Yes', 'Yes', 'No']))
        self.abortTraffic()

