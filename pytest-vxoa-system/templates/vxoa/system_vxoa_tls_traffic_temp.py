import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64


class SystemVxoaTLSTrafficTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1.Configure IPSec Tunnel between SP1 and SP2
    2.Verify the tunnels are up
    3.On server tg, set up apache server and use the ssl configuration
    4.Configure Optimization Policy on both appliances
    5.Verify the SSL-Session Protocol and Cipher Suite
    6.Generate SSL traffic on client tg, and verify the flow data is correct
        TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
         Certificates NOT installed:
            spa: Yes, Yes, Yes, No
            spb: Yes, Yes, Yes, No
    7.Install SSL Certificates and SSL CA Certificates on both appliances
    8.Generate SSL traffic on client tg, and verify the flow data is correct
       TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
         Certificates installed:
            spa: Yes, Yes, Yes, Yes
            spb: Yes, Yes, Yes, Yes
    author: xkong
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        # 1024,2048
        self.numbit = None
        # protocol_version,SSLv3,TLS1,TLS1.1,TLS1.2
        self.tlsVersion = None
        # key_exchanges,rsa,dh,dhe,ecdhe
        self.key_exchange = None
        # digests_hash,md5,sha1,sha2,sha256,sha384,sha512
        self.hash = None
        # cipher_algorithm,aes128,aes256,rc4,des3
        self.cipher_algorithm = None

        # Config cipher suite for server
        # SSLv3 	all SSL version 3.0 ciphers
        # TLSv1 	all TLS version 1.0 ciphers
        # 'TLSv1:kRSA:aRSA:AES:SHA1:!RC4:!MD5:!ADH:!DH:!EDH:!DSS:!3DES:+HIGH:!MEDIUM'
        self.server_cipher_suite = None

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.ssl_dir = '/home/ssl_test'
        self.certs_path = "resources/certs/tlscerts/"
        self.httpd_conf_file = "/usr/local/apache/conf/httpd.conf"
        self.port = self.drive_data['port']
        self.passphrase = self.drive_data['passphrase'][0]
        self.opt_data_app = self.drive_data['opt_data'][0]  # https
        self.tunnelName = []
        self.isSaaSOptimization = False
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.init()

        # self.cert = "<redacted-ip>_1024_des3_sha1"
        self.cert = self.tga['datapath_ip'].strip() + "_" + self.numbit + '_' + self.cipher_algorithm + "_" + self.hash
        self.crt_file = self.certs_path + self.cert + '.crt'
        self.key_file = self.certs_path + self.cert + '.key'
        self.root_file = self.certs_path + 'cacert.pem'

        self.sp_version = getApplianceVersion(self.spsessions[0], 'first_3d_int')
        self.url_list = []

        self.server_name = self.tga['datapath_ip'].strip()

        if self.isSaaSOptimization:
            # login.microsoftonline.com
            self.server_name = self.drive_data['server_name'][0]
            '''
            # nslookup login.microsoftonline.com
            res= self.tgb['tgsess'].execute('nslookup %s' % self.server_name)
            self.domainIP = re.findall(r'Address: (.*)',res)[0].strip()
            self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
            self.wanem_dpip = self.tb_para['WANEM_DPIP2']
            '''

        self.__checkBlacklist()

    def __checkBlacklist(self):
        num = 0
        for sess in self.spsessions:
            output = sess.execute("tunbug 7280")
            num_list = re.findall(r'Blacklist add new SSL.*: (.*)', output)
            num = len(num_list)
            if num > 0:
                self.step.genInfo('Need to reboot to clear blacklist.')
            else:
                self.step.genInfo('It is ok for no ssl blacklist.')
        if num > 0:
            self.__removeCertificates()

            time.sleep(5)
            for sess in self.spsessions:
                sess.execute("wr m")
                sess.execute("reboot noconfirm")

            session.waitForAppliancesToReboot(self.spsessions)
            time.sleep(50)
            self.spsessions = [ApplianceSession(x) for x in self.sps]


    def systemVxoaTLSTrafficTemp(self):
        self.step.genStep('Configure IPSec Tunnel between SP1 and SP2')
        self.tunnelName = self.__createIPSecTunnels()
        assert_true(self.__verifyTunnelStatus())

        if self.isSaaSOptimization:
            # self.__configRouteOnTG()
            self.__setUpOptimizingSaaSServices()

            self.__addLanRoutes()

            if self.sp_version >= 816 or self.sp_version == 0:
                self.__configRoutePolicy365()
                self.__configOptMap365()
            else:
                self.__configRoutePolicy()
                self.__configOptMap()
        else:
            self.__disableSaaSServices()
            self.__setUpServerTg()

            self.__configOptMap()

        self.__enableLocalSubnets()

        self.__verifyTlsVersionAndCipherSuite()

        self.waitForFlowsCount(10)

        if self.isSaaSOptimization:
            self.url_list = self.__getAvailableUrls()
            self.server_name = self.url_list[0]

        self.__verifySslTraffic(['Yes', 'Yes', 'Yes', 'No'])

        if self.isSaaSOptimization:
            # To fully compress SSL traffic for a SaaS service, the appliance must decrypt it and then re-encrypt it.
            self.__uploadAndReplaceSslCertificates()
        else:
            self.__installSslCertificates()
            self.__installSslCACertificates()

        self.__verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes'])

    def waitForFlowsCount(self, count):
        for other_app in ["yes", "no"]:
            for i in range(100):
                flows = applianceGet(RestURL.FLOWS, other_app)['flows']
                if len(flows) <= count:
                    break
                else:
                    time.sleep(10)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    # Create IPSec Tunnel between SP1 and SP2
    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        tunnel_names = []
        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tga['app_ip'].strip() if i == 0 else self.tgb['app_ip'].strip()
            remote_ip = self.tgb['app_ip'].strip() if i == 0 else self.tga['app_ip'].strip()
            tunnel_names.append(hostname)
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (hostname, local_ip, remote_ip))
            sess.execute(("interface tunnel %s ipsec preshared-key ecorg-" + lab_credentials.get('ip_0766') + "-" + lab_credentials.get('ip_0769')) % hostname)
            sess.execute("interface tunnel %s ipsec enable" % hostname)
            sess.execute("interface tunnel %s admin up" % hostname)
        return tunnel_names

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if 'Oper' in list(response.keys()) and (response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle'):
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def __setUpServerTg(self):
        # On server tg, set up apache server and use the ssl configuration
        # Ssl certificates are well-prepared under directory "/home/ssl_test" on server tg
        self.step.genStep('Copy certs from local to server tg.')
        self.tga['tgsess'].execute("mkdir %s" % self.ssl_dir)
        doScp(self.tga['login'], self.tga['password'], self.tga['mgmt_addr'], self.ssl_dir,
              [self.crt_file, self.key_file, self.root_file])
        self.step.genStep('Set up Apache server and use ssl configuration.')
        protocol_version = self.tlsVersion
        if self.tlsVersion != 'SSLv3':
            protocol_version = self.tlsVersion[:3] + 'v' + self.tlsVersion[3:]
        configure_content = (
            "Listen 443\n"
            "<VirtualHost %s:443>\n"
            "DocumentRoot '%s'\n"
            "ServerName %s:443\n"
            "SSLEngine on\n"
            "SSLProtocol -all +%s\n"
            "SSLCipherSuite %s\n"
            "SSLCertificateFile %s/%s.crt\n"
            "SSLCertificateKeyFile %s/%s.key\n"
            "SSLCertificateChainFile %s/cacert.pem\n"
            "<Directory '%s'>\n"
            "AllowOverride All\n"
            "</Directory>\n"
            "</VirtualHost>\n"
            % (self.tga['datapath_ip'].strip(), self.ssl_dir, self.tga['datapath_ip'].strip(), protocol_version,
               self.server_cipher_suite, self.ssl_dir, self.cert, self.ssl_dir, self.cert, self.ssl_dir, self.ssl_dir)
        )
        cmds = ["cd %s" % self.ssl_dir,
                "echo '%s' > %s/%s.conf" % (configure_content, self.ssl_dir, self.cert),
                "sed -i /Include.*home.*ssl_test.*/d %s" % (self.httpd_conf_file),
                """echo 'Include "%s/%s.conf"' >> %s""" % (self.ssl_dir, self.cert, self.httpd_conf_file),
                "/usr/local/apache/bin/apachectl stop", "/usr/local/apache/bin/apachectl start"]
        for cmd in cmds:
            self.step.genInfo('Execute: %s' % cmd)
            self.step.genInfo('Response: %s' % self.tga['tgsess'].execute(cmd))

    def __installSslCertificates(self):
        # Install SSL Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add SSL Certificates: %s, %s on both appliances.' % (self.crt_file, self.key_file))
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.__64encodeFile(self.crt_file)
        json_data['isPfxCert'] = 'false'
        json_data['keyData'] = self.__64encodeFile(self.key_file)
        json_data['keyPassPhrase'] = ""   #self.passphrase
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

    def __removeCertificates(self):
        self.step.genStep('Remove SSL certificates from on both appliances.')
        # {"config":{"host":{}}}
        json_data = {"config": {"host": {}}}
        for app in ['no', 'yes']:
            resRes = appliancePost(RestURL.SSLCERTS, json_data, app)
            assert_equal(resRes['value'], "Set successful.")

        self.step.genStep('Remove SSL CA certificates from on both appliances.')
        # {"config":{"auth":{}}}
        json_data = {"config": {"auth": {}}}
        for app in ['no', 'yes']:
            resRes = appliancePost(RestURL.SSLCACERTS, json_data, app)
            assert_equal(resRes['value'], "Set successful.")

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

    def __64encodeFile(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read().encode("utf-8")).decode('ascii')
            self.step.genInfo(encoded_string)
            return encoded_string

    def __configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            deleteOptPolicies(sess)
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any')
            sess.execute(
                'opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def __configOptMap365(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')

        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])
        if self.beyond817:
            self.spsessions[0].execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app Office365* dscp any vlan any')
        else:
            self.spsessions[0].execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any')
        self.spsessions[0].execute(
            'opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        self.spsessions[1].execute(
            'opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app Office365* dscp any vlan any')
        self.spsessions[1].execute(
            'opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def __verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        for flag in ['no']:
            app_name = 'appliance A'
            tunnel_name = self.tunnelName[0]
            if flag == 'yes': app_name = 'appliance B'
            if flag == 'yes': tunnel_name = self.tunnelName[1]
            self.step.genStep(
                'Generate SSL traffic from client tg using openssl s_client. --%s  tunnel-%s' % (app_name, tunnel_name))
            self.step.genInfo(
                '[TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status]')
            self.step.genInfo(exp_data)
            if self.tlsVersion == 'SSLv3':
                tls_version = '-ssl3'
            else:
                tls_version = '-' + self.tlsVersion.lower().replace('.', '_')
            # Verify the flow detail is correct
            # For Optimization sections, value of "Map Name" should be "map1" and value of "Priority in Map" should be 10
            assert_true(self.__getFlowDetails(flag, exp_data, tls_version, tunnel_name))
            self.step.genStep('Remove the downloaded data.')
            self.tgb['tgsess'].execute('rm -f test_ssl*')

    def __getAvailableUrls(self):
        output_lines = self.spsessions[0].execute("tunbug hs").splitlines()
        url_lines = []
        for line in output_lines:
            if ":" in line or line.startswith("*") or "tunbug" in line or line=='':
                continue
            else:
                url_lines.append(line)

        return url_lines

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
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
        return details

    def __getFlowDetails(self, app, exp_data, tls_version, tunnel_name):
        json_data = {}
        if self.isSaaSOptimization:
            self.step.genStep('We need to try url one by one until pass: %s' % str(self.url_list))
        else:
            for i in range(10):
                self.url_list.append(self.server_name)
        for i in range(10):
            for url in self.url_list:
                self.__clearFlows()
                ips = [self.__getIPbyDomainName(sess=self.tga['tgsess'], domain_name=url), self.tgb['datapath_ip'].strip()]
                self.step.genStep('Try %s...%s' % (url, str(ips)))
                self.step.genInfo("openssl s_client -connect %s:%s %s -cipher '%s'" % (
                url, self.port[0], tls_version, self.server_cipher_suite))
                self.tgb['tgsess'].execute("nohup openssl s_client -connect %s:%s %s -cipher '%s' &" % (
                url, self.port[0], tls_version, self.server_cipher_suite), timeout=20)
                #self.spsessions[0].execute("show active-flows")
                if self.isSaaSOptimization and self.sp_version >= 816:
                    json_data = self.getFlowDetailRestByIPs(col=3, val='Office365', ips=[], other_app=app)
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
                            if json_data['Map Name'] == 'map1' and json_data['Priority in Map'] == '10' \
                                    and json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                                'TCP Acceleration Status'] == exp_data[1] \
                                    and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                                'SSL Acceleration Status'] == exp_data[3]:
                                return True
                    self.step.genInfo('Wait for 1 seconds.')
                    time.sleep(1)
                else:
                    json_data = self.getFlowDetailRestByIPs(col=3, val='https', ips=ips, other_app=app)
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
                            if json_data['Map Name'] == 'map1' and json_data['Priority in Map'] == '10' \
                                    and json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                                'TCP Acceleration Status'] == exp_data[1] \
                                    and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                                'SSL Acceleration Status'] == exp_data[3]:
                                return True
                    self.step.genInfo('Wait for 1 seconds.')
                    time.sleep(1)
        return False

    def __verifyTlsVersionAndCipherSuite(self):
        # openssl s_client -connect <redacted-ip>:443 -msg -cert test.crt  -key test.key -tls1 -debug
        # -ssl3  - just use SSLv3
        # -tls1    Just use TLSv1
        # -tls1_1  Just use TLSv1.1
        # -tls1_2  Just use TLSv1.2
        # -no_ssl3  Just disable SSLv3
        # -no_tls1  Just disable TLSv1
        # -no_tls1_1 Just disable TLSv1.1
        # -no_tls1_2  Just disable TLSv1.2
        # SSL-Session:
        # Protocol  : TLSv1
        # Cipher    : AES256-SHA
        self.step.genStep('Verify SSL-Session Protocol: %s is correct' % self.tlsVersion)

        if self.tlsVersion == 'SSLv3':
            tls_version = '-ssl3'
        else:
            tls_version = '-' + self.tlsVersion.lower().replace('.', '_')
        self.step.genInfo("openssl s_client -connect %s:%s %s -cipher '%s'" % (
        self.server_name, self.port[0], tls_version, self.server_cipher_suite))
        res = self.tgb['tgsess'].execute("openssl s_client -connect %s:%s %s -cipher '%s'" % (
        self.server_name, self.port[0], tls_version, self.server_cipher_suite), timeout=20)
        acuSessionTlsVersion = re.findall(r'Protocol  :(.*)', res)[0].strip()
        self.step.genInfo('Actual Protocol version: %s' % acuSessionTlsVersion)
        protocol_version = self.tlsVersion
        if self.tlsVersion != 'SSLv3':
            protocol_version = self.tlsVersion[:3] + 'v' + self.tlsVersion[3:]
        assert_equal(acuSessionTlsVersion, protocol_version)

        self.__verifyProtocolVersion(res)

        self.__verifyCipherSuite(res)

    def __verifyProtocolVersion(self, res):
        self.step.genStep('Verify the protocol version is correct on server')
        # New, SSLv3, Cipher is AES256-SHA
        acuTlsVersion = re.findall(r'New,(.*), Cipher is', res)[0].strip()
        self.step.genInfo('Actual Protocol version: %s on server' % acuTlsVersion)
        # protocol_version,SSLv3,TLS1,TLS1.1,TLS1.2
        if self.tlsVersion == self.drive_data['protocol_version'][3]:
            excTlsVersion = ['TLSv1.2', 'TLSv1/SSLv3']
        else:
            excTlsVersion = ['SSLv3', 'TLSv1/SSLv3', 'TLSv1.0']
        self.step.genInfo('Expected Protocol version: %s on server' % excTlsVersion)
        assert_true(acuTlsVersion in excTlsVersion)

    def __verifyCipherSuite(self, res):
        self.step.genStep('Verify the cipher suite is correct on server')
        # New, SSLv3, Cipher is AES256-SHA
        cipher = re.findall(r'Cipher is(.*)', res)[0].strip()
        self.step.genInfo('Actual cipher suite is %s' % cipher)
        # digests_hash,md5,sha1,sha2,sha256,sha384,sha512
        if self.key_exchange == self.drive_data['key_exchanges'][0]:
            if self.hash == self.drive_data['digests_hash'][0]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_rsa_md5'][0])
            elif self.hash == self.drive_data['digests_hash'][1]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_rsa_sha1'][0])
            elif self.hash == self.drive_data['digests_hash'][3]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_tls12_rsa_sha256'][0])
            else:
                assert_true(cipher != '(NONE)')
                assert_true(False, "The cipher suite is default on server.")
        elif self.key_exchange == self.drive_data['key_exchanges'][2]:
            if self.hash == self.drive_data['digests_hash'][0]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_edh_md5'][0])
            elif self.hash == self.drive_data['digests_hash'][1]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_edh_sha1'][0])
            elif self.hash == self.drive_data['digests_hash'][3]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_tls12_edh_sha256'][0])
            elif self.hash == self.drive_data['digests_hash'][4]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_tls12_edh_sha384'][0])
            else:
                assert_true(cipher != '(NONE)')
                assert_true(False, "The cipher suite is default on server.")
        elif self.key_exchange == self.drive_data['key_exchanges'][3]:
            if self.hash == self.drive_data['digests_hash'][0]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_ecdhe_md5'][0])
            elif self.hash == self.drive_data['digests_hash'][1]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_ecdhe_sha1'][0])
            elif self.hash == self.drive_data['digests_hash'][3]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_tls12_ecdhe_sha256'][0])
            elif self.hash == self.drive_data['digests_hash'][4]:
                assert_equal(cipher, self.drive_data['server_cipher_suite_tls12_ecdhe_sha384'][0])
            else:
                assert_true(cipher != '(NONE)')
                assert_true(False, "The cipher suite is default on server.")

    def __setUpOptimizingSaaSServices(self):
        # Enable SaaS optimization enables the appliance to contact Ecorg's Unity Cloud Intelligence Service and download information about SaaS services.
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        if "saas enable" in output:
            self.step.genStep('We have enabled SaaS optimization on both appliances.')
            return

        self.step.genStep('Using CLI command to enable SaaS optimization on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas enable")
            sess.execute("write memory")
        time.sleep(6)

        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Cloud application config in appliance %s' % appName)
            for i in range(10):
                self.step.genStep('Loop [%s]----Get Cloud Application' % (i))
                allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, app)
                if allCloudRes != {} and 'application' in allCloudRes:
                    self.__optionOffice365(allCloudRes, app)
                    break
                else:
                    self.step.genInfo('Wait for 1 seconds')
                    time.sleep(1)

    def __optionOffice365(self, allCloudRes, app):
        self.step.genStep('Using Rest API to option Office365 in optimization table')
        countFlag = 0
        for appNum in allCloudRes['application']:
            if  "Office365" in allCloudRes['application'][appNum]['app_name']:
                json_data = {"num_pings": allCloudRes['num_pings'],
                             "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                              "self": allCloudRes['application'][appNum]['self'],
                                              "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                              "enabled": True,
                                              "app_name": allCloudRes['application'][appNum]['app_name'], "ports": "",
                                              "client_enabled": True,
                                              "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                              "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                             "rtt_interval": allCloudRes['rtt_interval'],
                             "enable": True,
                             "user_modifed": allCloudRes['user_modifed']
                             }
                res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, app)
                assert_equal(res, "Successfully applied SaaS Optimization changes")
                countFlag = 1
        if countFlag == 0:
            assert_true(False, "Couldn't find Office365 in the optimization table")

    def __disableSaaSServices(self):
        self.step.genStep('Using CLI command to disable SaaS optimization on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas disable")
            sess.execute("write memory")

    def __configRoutePolicy(self):
        # Add route policy on appliance A, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i, sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any')
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def __configRoutePolicy365(self):
        # Add route policy on appliance A, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[0].execute('route-map map1 10 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any')
        self.spsessions[0].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[0])
        self.spsessions[1].execute(
            'route-map map1 10 match protocol ip any-ipv4 any-ipv4 app Office365* dscp any vlan any')
        self.spsessions[1].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[1])
        time.sleep(3)

    def __addLanRoutes(self):
        # LAN routes provide next-hop addresses for traffic going to LAN-side networks that are not directly connected to an in-line (bridge mode) appliance.
        self.step.genStep('Add LAN route on appliance A')
        if self.beyond817:
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s dir from-wan') % self.tga['datapath_ip'].strip())
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s metric 51') % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

    def __uploadAndReplaceSslCertificates(self):
        self.step.genStep('Setting up SSL Signing Authority for SaaS by Rest API')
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
            self.step.genInfo("Use key file: %s, crt file: %s" % (self.key_file, self.crt_file))
            # {"certificateData":"","keyData":"","isPfxCert":false,"certPassword":"","keyPassPhrase":"<redacted>"}
            resData = appliancePost(RestURL.SSLSUBSTITUTECERT_VALIDATION, json_data, app)
            assert_equal(resData['value'], "Action set successful.")

            self.step.genInfo('Post the ssl CA certs by appliance %s API.' % appName)
            # {"config":{"signing":{"d619dbbf5b28048c14fe0892fe7ab8a8":{"cert":"","key":""}},"cert-substitution":true,"builtin_signing":false}}
            json_data_ssl = {"config": {"signing": {
                resData['results'][11]['id']: {"cert": resData['results'][0]['cert'],
                                               "key": resData['results'][1]['key']}}, "cert-substitution": True,
                                        "builtin_signing": False}}
            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePost(RestURL.SSLSUBSTITUTECERT, json_data_ssl, app)
            assert_equal(resRes['value'], "Set successful.")

    def __configRouteOnTG(self):
        self.step.genStep('Add IP address and domain name %s to hosts file on TGB' % self.server_name)
        # echo 'test23 login.microsoftonline.com' >> /etc/hosts
        cmd = "echo '%s %s'>> /etc/hosts" % (self.domainIP, self.server_name)
        self.step.genInfo('Execute: %s' % cmd)
        self.tgb['tgsess'].execute(cmd)
        time.sleep(2)
        self.step.genStep('Add route on TGB')
        self.step.genInfo(
            'Execute: %s' % self.tgb['tgsess'].execute('ip route add %s via %s' % (self.domainIP, self.wanem_dpip)))

    def __clearFlows(self):
        for i, sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            if self.isSaaSOptimization:
                self.__disableSaaSServices()
                self.step.genStep('Delete route policy on both appliance')
                deleteRoutePolicies(self.spsessions[0])
                deleteRoutePolicies(self.spsessions[1])

                self.step.genStep('Delete LAN route on appliance A')
                if self.beyond817:
                    self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.tga['datapath_ip'].strip())
                else:
                    self.spsessions[0].execute(('no ip datapath route 0.0.0.0 /0 %s') % (self.tga['datapath_ip'].strip()))

                self.step.genStep('Delete SSL certificates from on both appliances.')
                json_data = {"config": {"signing": {}, "cert-substitution": False, "builtin_signing": True}}
                for app in ['no', 'yes']:
                    resRes = appliancePost(RestURL.SSLSUBSTITUTECERT, json_data, app)
                    assert_equal(resRes['value'], "Set successful.")
                '''
                self.step.genStep('Restore the /etc/hosts on TGB')
                # sed -i /23.100.32.142.*/d /etc/hosts
                cmd = "sed -i /%s.*/d /etc/hosts" % self.domainIP
                self.step.genInfo('Execute: %s' % cmd)
                self.tgb['tgsess'].execute(cmd)
                self.step.genStep('Delete route on TGB')
                self.step.genInfo('Execute: %s' % self.tgb['tgsess'].execute('ip route del %s via %s' % (self.domainIP, self.wanem_dpip)))
                '''
            else:
                self.step.genStep('Delete the test_ssl from TGA and restart httpd server.')
                cmds = ["sed -i /Include.*home.*ssl_test.*/d %s" % self.httpd_conf_file,
                        "/usr/local/apache/bin/apachectl stop", "/usr/local/apache/bin/apachectl start",
                        "rm -rf %s" % self.ssl_dir]
                for cmd in cmds:
                    self.step.genInfo('Execute: %s.' % cmd)
                    self.step.genInfo('Response: %s.' % self.tga['tgsess'].execute(cmd))
                self.__removeCertificates()
            self.step.genStep('Remove Optimization policy on both appliances.')
            for sess in self.spsessions:
                deleteOptPolicies(sess)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


