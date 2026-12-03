import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import lab_credentials
import base64

pytestmark = [
    pytest.mark.systemtest_vxoa_offshore7,
    pytest.mark.system_https_certificate,
    pytest.mark.TestSSLCertificateWorksWithHttpsCertificate
]
class TestSSLCertificateWorksWithHttpsCertificate(FlowsHelpers, TestCase):
    """
    VXOA-28360: Installing HTTPS Appliance Certificate Should Have No Effect on SSL/SSL CA Certificates
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.opt = {}
        self.opt['Map Name'] = 'map1'
        self.opt['Priority in Map'] = '10'
        self.opt['Network Memory'] = 'Balanced'
        self.opt['TCP Acceleration Configured'] = 'Yes'
        self.opt['TCP Acceleration Status'] = 'Yes'
        self.opt['SSL Acceleration Configured'] = 'Yes'
        self.opt['SSL Acceleration Status'] = 'Yes'
        self.port = "443"
        self.certs_path = "resources/certs/"
        self.passphrase = lab_credentials.get('ssl_key_passphrase')
        self.crt_file = self.certs_path + 'upgrade_offshore2.crt'
        self.key_file = self.certs_path + 'upgrade_offshore2.key'
        self.root_file = self.certs_path + 'upgrade_offshore2_cacert.pem'

        self.https_key_file = self.certs_path + 'domain_https.key'
        self.https_crt_file = self.certs_path + 'domain_https.crt'

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIPs = []
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.init()

    def verifyFlow(self):
        """
        Send and verify SSL flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        for i in [0,1]:
            self.spsessions[i].execute("interface tunnel %s ipsec enable" % self.tunnels[0][i])
            self.spsessions[i].execute("interface tunnel %s ipsec enable" % self.tunnels[1][i])

        time.sleep(10)
        self.step.genInfo("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))
        self.tgs[1]['tgsess'].execute("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))

        if len(self.opt) > 0:
            self.step.genStep("Get flow details - Optimization section.")

            try_times = 1
            details = None
            while (try_times < 10):
                try:
                    json_data = self.getFlowDetailRest(col=27, val=self.tunnels[0][0], other_app="no")
                    if json_data != {}:
                        details = json_data['General']['Optimization']
                    else:
                        self.tgs[1]['tgsess'].execute("killall openssl")
                        time.sleep(2)
                        self.tgs[1]['tgsess'].execute("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))
                        try_times += 1
                        time.sleep(5)
                        continue
                except (urllib.error.HTTPError, urllib.error.URLError) as e:
                    self.step.genInfo(
                        'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                    try_times += 1
                    time.sleep(5)
                    continue
                break

            self.step.genStep("Verify option values are correct.")
            for opt_key, opt_value in self.opt.items():
                assert_true(details[opt_key] == opt_value, "Failed to verify value: %s, Expect: %s, Actual: %s" %(opt_key, opt_value, details[opt_key]))

    def configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        self.step.genInfo("Add Opt Policies.")
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

        for i in [0, 1]:
            self.spsessions[i].execute("opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any")
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable")
            self.spsessions[i].execute("write memory")

        self.__removeCertificates()

        self.__installSslCertificates()
        self.__installSslCACertificates()
        self.__installHttpsCertificates()

    def __removeCertificates(self):
        self.step.genStep('Remove SSL certificates from on both appliances.')
        #{"config":{"host":{}}}
        json_data = {"config":{"host":{}}}
        for app in ['no','yes']:
            resRes = appliancePost(RestURL.SSLCERTS, json_data, app)
            assert_equal(resRes['value'],"Set successful.")

        self.step.genStep('Remove SSL CA certificates from on both appliances.')
        #{"config":{"auth":{}}}
        json_data = {"config":{"auth":{}}}
        for app in ['no','yes']:
            resRes = appliancePost(RestURL.SSLCACERTS, json_data, app)
            assert_equal(resRes['value'],"Set successful.")

    def __installSslCertificates(self):
        # Install SSL Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add SSL Certificates: %s, %s on both appliances.' % (self.crt_file, self.key_file))
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.__64encodeFile(self.crt_file)
        json_data['isPfxCert'] = 'false'
        json_data['keyData'] = self.__64encodeFile(self.key_file)
        json_data['keyPassPhrase'] = self.passphrase
        self.step.genInfo('Json data: %s' % json_data)
        for app in ['no', 'yes']:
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

    def __installHttpsCertificates(self):
        # Install Https Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add HTTPS Certificates: %s, %s on both appliances.' % (self.https_crt_file, self.https_key_file))
        json_data = {}
        json_data['certificateData'] = self.__64encodeFile(self.https_crt_file)
        json_data['chain'] = ''
        json_data['keyData'] = self.__64encodeFile(self.https_key_file)
        json_data['keyPassPhrase'] = ''
        self.step.genInfo('Json data: %s' % json_data)
        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Post the ssl certs data by appliance %s API.' % appName)
            resData = appliancePost(RestURL.HTTPSCERTIFICATE_DATA, json_data, app)
            assert_equal(resData['value'], "Action set successful.")

            self.step.genInfo('Post the ssl certs by appliance %s API.' % appName)
            resRes = appliancePost(RestURL.HTTPSCERTIFICATE_CONFIG, json_data, app)
            assert_equal(resRes['value'], "Set successful.")

    def __64encodeFile(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read())
            self.step.genInfo(encoded_string)
            return encoded_string

    def __installSslCACertificates(self):
        # Install SSL CA Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add SSL CA Certificates: %s.' % (self.root_file))
        # {"certificateData":"","isPfxCert":false,"certPassword":""}
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.__64encodeFile(self.root_file)
        json_data['isPfxCert'] = 'false'
        self.step.genInfo('Json data: %s' % json_data)
        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Post the ssl certs data by appliance %s API.' % appName)
            resData = appliancePost(RestURL.SSLCACERTS_VALIDATION, json_data, app)
            assert_equal(resData['value'], "Action set successful.")

            self.step.genInfo('Post the ssl CA certs by appliance %s API.' % appName)
            # {"config":{"auth":{:{"cert":}}}}
            json_data_ssl = {
                "config": {"auth": {resData['results'][10]['id']: {"cert": resData['results'][0]['cert']}}}}
            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePost(RestURL.SSLCACERTS, json_data_ssl, app)
            assert_equal(resRes['value'], "Set successful.")

    def test_SSLCertificateWorksWithHttpsCertificate(self):
        self.step.genStep("Create tunnels between the two appliances on Wan0/Wan1 interfaces")
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']],
                       [self.tb_para['SP3_APPIP'], self.tb_para['SP4_APPIP']]]

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        deleteTunnel(self.spsessions)
        self.tunnels = []
        for i, wanIP in enumerate(self.wanIPs):
            tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
            tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
            self.tunnels.append([tunnel_a, tunnel_b])
            self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
            self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

        self.step.genStep("Verify tunnel(s) is up.")
        for tunnel in self.tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

        self.step.genStep("Configure Optimization Policies -> Network Memory")
        self.configRules()

        self.step.genStep("Run CIFS traffic; and verify that traffic is optimized")
        self.verifyFlow()

    def tearDown(self):
        try:
            #self.step.genStep('Restore all appliances to the original version.')
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
