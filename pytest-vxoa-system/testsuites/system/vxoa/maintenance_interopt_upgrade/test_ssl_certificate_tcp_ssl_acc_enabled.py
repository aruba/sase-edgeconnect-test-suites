import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import lab_credentials
import base64

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_inline,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestSSLCertificateTCPSSLAccEnabled
]
class TestSSLCertificateTCPSSLAccEnabled(SystemUpgradeOptPoliciesTrafficNetworkMemoryTemp, FlowsHelpers, TestCase):
    """
    vxoa-4495:TC#48_SSL Certificate With TCP and SSL Acceleration Enabled
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        # self.prev_version = ['7.3']
        # self.next_version = ['8.1']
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
        self.crt_file = self.certs_path + (lab_credentials.get('ip_1232') + '_1024_des3_sha1.crt')
        self.key_file = self.certs_path + (lab_credentials.get('ip_1232') + '_1024_des3_sha1.key')
        self.root_file = self.certs_path + (lab_credentials.get('ip_1232') + '_cacert.pem')
        self.skip_errors = True

    def verifyFlow(self):
        """
        Send and verify SSL flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        for i in [0,1]:
            self.spsessions[i].execute("show tunnel summary")
            self.spsessions[i].execute("interface tunnel %s ipsec enable" % self.tunnels[0][i])
            self.spsessions[i].execute("interface tunnel %s ipsec enable" % self.tunnels[1][i])

        time.sleep(10)
        self.step.genInfo("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))
        self.tgs[1]['tgsess'].execute("openssl s_client -connect %s:%s &" % (self.tb_para['TG1_DPIP'], self.port), timeout=1)

        if len(self.opt) > 0:
            self.step.genStep("Get flow details - Optimization section.")

            try_times = 1
            details = None
            while (try_times < 10):
                try:
                    json_data = self.getFlowDetailRest(col=27, val=self.tunnels[0][0], other_app="no")
                    if json_data != {}:
                        if "Optimization" in list(json_data['General'].keys()):
                            details = json_data['General']['Optimization']
                        if "Optimization" in list(json_data.keys()):
                            details = json_data['Optimization']['Optimization']
                        self.step.genStep("Verify option values are correct.")
                        for opt_key, opt_value in self.opt.items():
                            if details[opt_key] != opt_value:
                                self.tgs[1]['tgsess'].execute("killall openssl")
                                self.tgs[1]['tgsess'].execute("openssl s_client -connect %s:%s &" % (self.tb_para['TG1_DPIP'], self.port), timeout=1)
                                self.step.genInfo("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))
                                try_times += 1
                                break
                    else:
                        self.tgs[1]['tgsess'].execute("killall openssl")
                        time.sleep(2)
                        self.tgs[1]['tgsess'].execute("openssl s_client -connect %s:%s &" % (self.tb_para['TG1_DPIP'], self.port), timeout=1)
                        self.step.genInfo("openssl s_client -connect %s:%s" % (self.tb_para['TG1_DPIP'], self.port))
                        try_times += 1
                        continue
                except (urllib.error.HTTPError, urllib.error.URLError) as e:
                    self.step.genInfo(
                        'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                    try_times += 1
                    time.sleep(5)
                    continue
                break

            assert_true(try_times < 9, details)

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

        if self.mx_version.startswith("7.3"):
            pass
        else:
            self.__removeCertificates()

        self.__installSslCertificates()
        self.__installSslCACertificates()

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


    def verifyRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true("ssl" in response and "balanced" in response)

    def test_SSLCertificateTCPSSLAccEnabled(self):
        self.systemUpgradeOptPoliciesTrafficNetworkMemoryTemp()

