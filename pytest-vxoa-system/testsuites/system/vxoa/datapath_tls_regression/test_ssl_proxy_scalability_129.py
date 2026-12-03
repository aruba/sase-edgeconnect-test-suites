import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_scalability_129
]
class TestSSLProxyFunctional129(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45378: Verify that SSL acceleration is successful when 10 Certificates are loaded to the appliances and the corresponding sessions are established
    author: ytan
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = ""
        self.status_list = []
        self.configureSaasApplicationOpt = False
        self.hashs_keys_list = [{"hash":"sha", "key": "1024"},
                           {"hash":"sha1", "key": "1024"},
                           {"hash":"sha256", "key": "1024"},
                           {"hash":"sha384", "key": "1024"},
                           {"hash":"md5", "key": "2048"},
                           {"hash": "sha", "key": "2048"},
                           {"hash": "sha1", "key": "2048"},
                           {"hash": "sha256", "key": "2048"},
                           {"hash": "sha384", "key": "2048"},
                           {"hash": "md5", "key": "2048"}
                            ]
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
        for i, hash_key in enumerate(self.hashs_keys_list):
            self.generate_certificate_command = "openssl req -x509 -%s -nodes -days 365 -newkey rsa:%s -keyout key_%02d.pem -out csr_%02d.pem" % (hash_key["hash"], hash_key["key"], i, i)
            self.step.genInfo(self.generate_certificate_command)
            self.tga['tgsess'].execute('%s -subj "/C=US/ST=CA/O=Ecorg Systems/CN=server-tga/emailAddress=<redacted-email>"' % self.generate_certificate_command)

        self.tga['tgsess'].execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo('Copy certificate file to local directory and tgb')
        os.system("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))
        self.tgb['tgsess'].execute(
            "sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

        if upload_cert:
            self.step.genInfo('Upload certificate files to appliances')
            self.installSslCertificates()

    def test_ssl_proxy_scalability_129(self):
        #SSL_129
        self.step.genStep('Verify that SSL acceleration is successful when 10 Certificates are loaded to the appliances and the corresponding sessions are established')

        self.prepareCertificate()
        self.verify_flows()
        self.verifySslTraffic(["Yes", "Yes", "Yes", "Yes"])
        self.abortTraffic()

    def verify_flows(self):
        for i in range(10):
            self.key_file = "key_%02d.pem" % i
            self.crt_file = "csr_%02d.pem" % i

            self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server -cert %s -key %s -accept 443 -msg"' % (self.crt_file, self.key_file))
            self.tga['tgsess'].execute("openssl s_server -cert %s -key %s -accept 443 &" % (self.crt_file, self.key_file), timeout=2)

            time.sleep(1)
            self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
            self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)

        self.step.genInfo(self.tga['tgsess'].execute("ps aux | grep openssl"))
        self.step.genInfo(self.tgb['tgsess'].execute("ps aux | grep openssl"))

        flows = self.fCli.getFlows(self.spsessions[0], ["443"])

        count_tunnel = 0
        for flow in flows['Flows']:
            if flow['tunnel'] in self.tunnelName:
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
        flows_ret = self.getFlowDetailRestByIPs(col=3, val=self.application_name,
                                                ips=[self.tga['datapath_ip'], self.tgb['datapath_ip']])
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

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_ret = []
        flows = []
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and (str(x[9]) in ips or str(x[16]) in ips)]
        details = {}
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

    def installSslCertificates(self):
        self.step.genStep('Add SSL Certificates: %s, %s on both appliances.' % (self.crt_file, self.key_file))

        json_data_ssl = {"config": {"host": {}}}
        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Post the ssl certs by appliance %s API.' % appName)

            resData_list = []
            for i in range(10):
                self.key_file = "key_%02d.pem" % i
                self.crt_file = "csr_%02d.pem" % i
                json_data = {}
                json_data['certPassword'] = ""
                json_data['certificateData'] = self.encode64File("/tmp/" + self.crt_file)
                json_data['isPfxCert'] = 'false'
                json_data['keyData'] = self.encode64File("/tmp/" + self.key_file)
                json_data['keyPassPhrase'] = self.passphrase
                self.step.genInfo('Json data: %s' % json_data)
                resData = appliancePost(RestURL.SSLCERTS_Data, json_data, app)
                assert_equal(resData['value'], "Action set successful.")
                resData_list.append(resData)

            # {"config": {"host": {"Unique key that identify the cert": {"cert": "","key": ""}}}}
            for resData in resData_list:
                json_data_ssl["config"]["host"][resData['results'][11]['id']] = {}
                json_data_ssl["config"]["host"][resData['results'][11]['id']]["cert"] = resData['results'][0]['cert']
                json_data_ssl["config"]["host"][resData['results'][11]['id']]["key"] = resData['results'][1]['key']

            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePost(RestURL.SSLCERTS, json_data_ssl, app)
            assert_equal(resRes['value'], "Set successful.")




