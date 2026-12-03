from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import os
import re
import base64
import lab_credentials

class SystemVxoaSSLProxyTrafficTemp(FlowsHelpers):
    """
    Steps of this template:
    Prerequisites:
    1. Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.
    2. Enable TCP Acceleration and SSL acceleration on the "Optimization policies"
    3. The general pre-requisites of the above section are adhered.
    Test Steps:
    1. On the "tgb" start an OpenSSL server with command "openssl s_server -cert csr.pem -key key.pem -accept 443 -cipher ECDHE-RSA-AES256-GCM-SHA384 -msg"
    2. On the "tga" start an OpenSSL client with command "openssl s_client -connect <redacted-ip>:443 -msg -CAfile csr.pem"
    3. Verify the SSL flows, the memory and CPU usage on the appliances
    4. From the Client initiate a renegotiation with "R" command and verify the session state.
    5. From the Server initiate a re-negotiation with "R" command and verify the session state.
    6. Either from client or from server terminate the SSL session.
    7. Verify the SSL flows, memory and CPU usage.
    8. Repeat the tests and restart the SSL server with different "named_curves" Ex: "-named_curve prime256v1"
    author: ytan
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createAllTgInfos()
        self.tgs_info_tcpdump = createAllTgInfos()
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.fCli = FlowsCli()
        self.tunnelName = []
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.tCli = TunnelsCli()

        self.crt_file = 'csr.pem'
        self.key_file = 'key.pem'

        self.passphrase = ''
        self.isSaaSOptimization = False
        self.check_flow_loops = 5
        self.is_test_r_command = False
        self.application_name = "https"

        self.server_name = self.tga['datapath_ip'].strip()
        self.ssl_dir = "/root/yotan"

        for sess in self.spsessions:
            sess.execute("dns cache flush")
            configSubnetsSharing(sess, 'enable')
            configLocalSubnetsSharing(sess, 'enable')

        self.restoreLabels()
        self.init()

    def before(self):
        # self.ciphers_file = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ciphers_support_%s.csv" % self.test_type.lower()

        #this should be read from a configuration file which include all cypher types tested
        #self.ciphers = ["ECDHE-RSA-AES256-GCM-SHA384"] #"ECDHE-ECDSA-AES256-GCM-SHA384"]
        self.ciphers = {}
        # with open(self.ciphers_file) as f:
        #     all_cipers = f.read().splitlines()
        #     for line in all_cipers:
        #         if line.startswith("#"):
        #             continue
        #         cipher, verify_strs = line.split(",")
        #         self.ciphers[cipher] = verify_strs

        # self.name_curves = ["prime256v1", "brainpoolP384r1"]
        self.name_curves = []

        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()

        self.step.genStep('Configure IPSec Tunnel between SP1 and SP2')
        self.tunnelName = self.createIPSecTunnels()

    def prepareCertificate(self):
        self.step.genStep('Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.')
        self.tga['tgsess'].execute("mkdir %s" % self.ssl_dir)
        self.tga['tgsess'].execute("cd %s" % self.ssl_dir)
        self.tga['tgsess'].execute("rm -rf *")
        #                          "openssl req -x509 -sha -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem"
        self.tga['tgsess'].execute('openssl req -x509 -sha1 -nodes -days 3650 -newkey rsa:2048 -keyout key.pem -out csr.pem -subj "/C=US/ST=CA/O=Example Org/CN=server-tga/emailAddress=automation@example.com"')

        self.tga['tgsess'].execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo('Copy certificate file to local directory and tgb')
        os.system("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))
        self.tgb['tgsess'].execute("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:%s/*.pem ./" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

        self.step.genInfo('Upload certificate files to appliances')
        self.installSslCertificates()

    def createCSRonAppliance(self):
        self.step.genInfo('Create ssl certs on appliance')
        json_data = {
                     "subject": "tga-server",
                     "country": "US",
                     "state": "CA",
                     "city": "Santa Clara",
                     "organization": "Ecorg Systems",
                     "organizationunit": "QA",
                     "passphrase": ""
                     }
        key_crt_dict = {}
        resData = appliancePost(RestURL.SSLSUBSTITUTECERT_CREATE, json_data, "no")
        assert_equal(resData['value'], "Action set successful.")
        self.step.genInfo('Save content to local /tmp directory')
        for data in resData['results']:
            if "pem_csr" in list(data.keys()):
                self.tga['tgsess'].execute("echo '%s' > /tmp/csr.pem" % data['pem_csr'])
                # os.system("echo '%s' > /tmp/csr.pem" % data['pem_csr'])
            if "pem_key" in list(data.keys()):
                self.tga['tgsess'].execute("echo '%s' > /tmp/key.pem" % data['pem_key'])
                # os.system("echo '%s' > /tmp/key.pem" % data['pem_key'])
        self.tga['tgsess'].execute('cd /tmp; openssl req -x509 -days 3650 -in csr.pem -key key.pem -out crt.pem -subj "/C=US/ST=CA/O=Example Org/CN=server-tga/emailAddress=automation@example.com"')
        os.system("sshpass -p %s scp -o StrictHostKeyChecking=no root@%s:/tmp/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"]))

    def systemVxoaSSLProxyTrafficTemp_Conformance(self):
        self.tga['tgsess'].execute("killall openssl")
        self.tgb['tgsess'].execute("killall openssl")
        self.tga['tgsess'].execute("cd /root/yotan")
        self.tgb['tgsess'].execute("cd")

        self.total_status_list = []
        self.name_curves_with_options = ['']
        for name_curve in self.name_curves:
            self.name_curves_with_options.append("-named_curve %s" % name_curve)

        for cipher in list(self.ciphers.keys()):
            self.prepareCertificate()
            for name_curve in self.name_curves_with_options:
                status = ""
                self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server %s -cert csr.pem -key key.pem -accept 443 -cipher %s -msg"' % (name_curve, cipher))
                output_server = self.tga['tgsess'].execute("openssl s_server %s -cert %s -key %s -accept 443 -cipher %s -msg" % (name_curve, self.crt_file, self.key_file, cipher), timeout=5)
                if self.passphrase != '':
                    self.tga['tgsess'].execute(self.passphrase)

                #self.tgs_info_tcpdump[0]['tgsess'].execute("nohup tcpdump -i eth1 port 443 -s 65535 -w /tmp/tga-server-%s.pcap &" % cipher, timeout=5)
                self.step.genInfo(output_server)

                time.sleep(5)
                self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
                out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout = 5)
                #self.tgs_info_tcpdump[1]['tgsess'].execute("nohup tcpdump -i eth1 port 443 -s 65535 -w /tmp/tgb-client-%s.pcap &" % cipher, timeout=5)
                self.step.genInfo(out_client)

                self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
                flow = False
                for i in range(self.check_flow_loops):
                    if self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                        flow = True
                        break
                    else:
                        self.tgs_info_tcpdump[1]['tgsess'].execute('echo %s > /tmp/tgb-client-%s.log' %(out_client, cipher))
                        self.step.genInfo("Terminate the openssl session on tgb and try again: Loop======%d" % i)
                        output = self.tgb['tgsess'].execute('\003')
                        self.tgs_info_tcpdump[1]['tgsess'].execute('killall openssl')
                        time.sleep(2)
                        output = self.tgb['tgsess'].execute('ps aux | grep openssl')
                        self.step.genInfo(output)
                        out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=5)

                # assert_true(flow, "There is wrong with flow.")
                # assert_true(self.verifySSLFlow())
                if not flow:
                    self.step.genInfo("There is wrong with flow %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                output = self.tgs_info_tcpdump[1]['tgsess'].execute("ps -aef | grep -i 'openssl' | grep -v 'grep' | awk '{ print $3 }'")
                if len(output.strip().split('\n')) > 1:
                    self.step.genInfo(output)
                    pass
                else:
                    self.step.genInfo("There is no openssl, start it")
                    self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=5)
                    time.sleep(2)

                self.step.genStep('From the Client initiate a renegotiation with "R" command and verify the session state.')
                output_client_all = self.tgb['tgsess'].execute('R', timeout=5)
                self.step.genInfo(output_client_all)
                # assert_true(self.__verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']))
                # assert_true(self.verifySSLFlow())
                if not self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                    self.step.genInfo("There is wrong with client R %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                self.step.genStep('From the Server initiate a re-negotiation with "R" command and verify the session state.')
                output_server_all = self.tga['tgsess'].execute('R', timeout=5)
                # assert_true(self.__verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']))
                # assert_true(self.verifySSLFlow())
                if not self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                    self.step.genInfo("There is wrong with server R %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                self.step.genStep('Either from client or from server terminate the SSL session.')
                # send control+c
                self.step.genInfo("Terminate the openssl session on tgb.")
                self.tgb['tgsess'].execute('\003')

                self.step.genInfo("Terminate the openssl session on tga.")
                self.tga['tgsess'].execute('\003')
                # self.tga['tgsess'].execute(chr(3))

                self.step.genStep('Verify the SSL flows, memory and CPU usage.')
                for i in range(20):
                    if not self.verifySSLFlow():
                        break
                    else:
                        time.sleep(2)
                # assert_true(i < 15, "Flow didn't disappear in %d seconds" % i * 2)
                if i > 15:
                    self.step.genInfo("Flow didn't disappear in %d seconds %s" % (i*2, cipher))
                    status = status + "F"
                else:
                    status = status + "T"

                self.step.genStep('Verify other options.')
                output = re.findall(r'TLS .*Handshake .*, ClientHello', output_client_all)
                self.step.genInfo(output)
                # assert_true(len(output) > 0)
                if len(output) == 0:
                    self.step.genInfo("No ClientHello message %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                output = re.findall(r'TLS .*Handshake .*, ServerHello', output_client_all)
                self.step.genInfo(output)
                # assert_true(len(output) > 0)
                if len(output) == 0:
                    self.step.genInfo("No ServerHello message %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                output = re.findall(r'TLS .*Handshake .*, Certificate', output_client_all)
                self.step.genInfo(output)
                # assert_true(len(output) > 0)
                if len(output) == 0:
                    self.step.genInfo("No Certificate message %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                certificate_text = self.tgb['tgsess'].execute("cat %s" % self.crt_file)
                # assert_true(certificate_text in output_client_all)
                if not certificate_text in output_client_all:
                    self.step.genInfo("No Certificate message %s" % cipher)
                    status = status + "F"
                else:
                    status = status + "T"

                self.step.genInfo("Expect result: %s, Actual result: %s" % (self.ciphers[cipher], status))
                assert_equal(self.ciphers[cipher], status)
                self.step.genStep('Repeat the tests and restart the SSL server with different "named_curves" Ex: "-named_curve prime256v1"')
                self.total_status_list.append("%s:%s:%s" %(cipher, name_curve, status))
                self.tgs_info_tcpdump[0]['tgsess'].execute('killall openssl')
                self.tgs_info_tcpdump[1]['tgsess'].execute('killall openssl')
                #self.tgs_info_tcpdump[0]['tgsess'].execute('killall tcpdump')
                #self.tgs_info_tcpdump[1]['tgsess'].execute('killall tcpdump')

    def systemVxoaSSLProxyTrafficTemp_Functional(self):
        self.tga['tgsess'].execute("killall openssl")
        self.tgb['tgsess'].execute("killall openssl")

        self.total_status_list = []

        if self.isSaaSOptimization:
            self.setUpOptimizingSaaSServices()

        status = ""
        self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server -cert %s -key %s -accept 443 -msg"' % (self.crt_file, self.key_file))
        output_server = self.tga['tgsess'].execute("openssl s_server -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file), timeout=5)
        if self.passphrase != '':
            self.tga['tgsess'].execute(self.passphrase)

        self.step.genInfo(output_server)

        time.sleep(5)
        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
        out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=50)
        self.step.genInfo(out_client)

        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        time.sleep(10)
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
            status = status + "F"
        else:
            status = status + "T"

        if self.is_test_r_command:
            self.step.genStep('From the Client initiate a renegotiation with "R" command and verify the session state.')
            output = self.tgb['tgsess'].execute('R', timeout=5)
            self.step.genInfo(output)
            if not self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                self.step.genInfo("There is wrong with client R")
                status = status + "F"
            else:
                status = status + "T"

            self.step.genStep(
                'From the Server initiate a re-negotiation with "R" command and verify the session state.')
            output = self.tga['tgsess'].execute('R', timeout=5)
            if not self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                self.step.genInfo("There is wrong with server R")
                status = status + "F"
            else:
                status = status + "T"

        self.step.genStep('Either from client or from server terminate the SSL session.')
        # send control+c
        self.step.genInfo("Terminate the openssl session on tgb.")
        output_client_all = self.tgb['tgsess'].execute('\003')
        self.step.genInfo(output_client_all)

        self.step.genInfo("Terminate the openssl session on tga.")
        output_server_all = self.tga['tgsess'].execute('\003')
        self.step.genInfo(output_server_all)
        # self.tga['tgsess'].execute(chr(3))

        self.step.genStep('Verify the SSL flows, memory and CPU usage.')
        for i in range(20):
            if not self.verifySSLFlow():
                break
            else:
                time.sleep(2)
        # assert_true(i < 15, "Flow didn't disappear in %d seconds" % i * 2)
        if i > 15:
            self.step.genInfo("Flow didn't disappear in %d seconds %s" % i * 2)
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

    def systemVxoaSSLProxyTrafficTemp_Functional_Multi_Sessions(self):
        for cipher in ["AES256-SHA256", "DHE-RSA-AES128-SHA"]:
            self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
            self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")

            if self.isSaaSOptimization:
                self.setUpOptimizingSaaSServices()
            else:
                self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server -cipher %s -cert %s -key %s -accept 443 -msg"' % (cipher, self.crt_file, self.key_file))
                output_server = self.tga['tgsess'].execute("openssl s_server -cipher %s -cert %s -key %s -accept 443 " % (cipher, self.crt_file, self.key_file), timeout=5)
                if self.passphrase != '':
                    self.tga['tgsess'].execute(self.passphrase)
                self.step.genInfo(output_server)

            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(5)

            self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
            if self.crt_file == "":
                self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % (self.tga['datapath_ip'].strip()), timeout=2)
                time.sleep(2)
                self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % (self.tga['datapath_ip'].strip()), timeout=2)
            else:
                self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)
                time.sleep(2)
                self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)

            time.sleep(1)

            flows = self.fCli.getFlows(self.spsessions[0], ["443"])

            count_tunnel = 0
            for flow in flows['Flows']:
                if flow['tunnel'] in self.tunnelName:
                    count_tunnel += 1

            assert_true(count_tunnel == 2)

            self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
            flow = False
            for i in range(self.check_flow_loops):
                if self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                    flow = True
                    break
                else:
                    self.step.genInfo("Terminate the openssl session on tgb and try again")
                    self.tgs_info_tcpdump[1]['tgsess'].execute("killall openssl")
                    time.sleep(2)
                    if self.crt_file == "":
                        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % (self.tga['datapath_ip'].strip()), timeout=2)
                        time.sleep(2)
                        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % (self.tga['datapath_ip'].strip()), timeout=2)
                    else:
                        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)
                        time.sleep(2)
                        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)

            assert_true(flow, "Flow is not TCP or SSL Acce")
            self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
            self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")

            self.step.genStep('Verify the SSL flows, memory and CPU usage.')
            for i in range(20):
                if not self.verifySSLFlow():
                    break
                else:
                    time.sleep(2)

            assert_true(i < 15, "Flow didn't disappear in %d seconds" % i * 2)

    def abortTraffic(self):
        self.step.genStep('Either from client or from server terminate the SSL session.')
        # send control+c
        self.step.genInfo("Terminate the openssl session on tgb.")
        output_client_all = self.tgb['tgsess'].execute('\003')
        self.step.genInfo(output_client_all)

        self.step.genInfo("Terminate the openssl session on tga.")
        output_server_all = self.tga['tgsess'].execute('\003')
        self.step.genInfo(output_server_all)

        self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
        self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")

    def startTraffic(self):
        self.total_status_list = []

        if self.isSaaSOptimization:
            self.setUpOptimizingSaaSServices()

        status = ""
        self.step.genStep('On the "tga" start an OpenSSL server with command "openssl s_server -cert %s -key %s -accept 443 -msg"' % (self.crt_file, self.key_file))
        output_server = self.tga['tgsess'].execute("openssl s_server -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file), timeout=5)
        if self.passphrase != '':
            self.tga['tgsess'].execute(self.passphrase)

        self.step.genInfo(output_server)

        time.sleep(5)
        self.step.genStep('On the "tgb" start an OpenSSL client with command "openssl s_client -connect %s:443 -msg -CAfile csr.pem"' % self.tga['datapath_ip'])
        out_client = self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -msg -CAfile %s' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=50)
        self.step.genInfo(out_client)

    def sendRCommand(self, on='client'):
        if on == 'client':
            self.step.genStep('From the Client initiate a renegotiation with "R" command and verify the session state.')
            output = self.tgb['tgsess'].execute('R', timeout=5)
            self.verify_Flows()
        else:
            self.step.genStep('From the Server initiate a re-negotiation with "R" command and verify the session state.')
            output = self.tga['tgsess'].execute('R', timeout=5)
            self.verify_Flows()

    def verifySSLFlow(self):
        ips = [self.tga['datapath_ip'], self.tgb['datapath_ip']]
        flows = self.fCli.getFlows(self.spsessions[0], ports=['443'])
        for flow in flows["Flows"]:
            if flow['tunnel'] == self.tunnelName[0] and sorted([flow['ip1'], flow['ip2']]) == sorted(ips):
                return True
        return False

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.ol = "ol_test"
        self.step.genStep("Add a new overlay '%s' with Boost License and apply it to appliances." % (self.ol))
        self.wan_labels = self.gmsrest.getWANLabels()

        self.step.genStep("Add acl on both appliances.")
        self.acl_name = "anything"
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': True,
                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []},
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                     "backup": []}}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=50, interval=20)

    # Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self, mode = "ipsec"):
        self.startOverlayManager(mode)
        self.add_Apply_Overlay()
        self.tunnel_name = "to_%s_%s" % (re.findall(r'Hostname: (\S*)', self.spsessions[1].execute("show hosts"))[0], self.ol)
        return self.tunnel_name

    def startOverlayManager(self, mode = "gre"):
        self.step.genStep("Start overlay manager service.")
        overlay_manager = {
            "tunnelMode": "ipsec",
            "ipsecUdpPortIncrement": 1000,
            "ipsecPresharedKey": None,
            "pollingInterval": 60,
            "overlayPaused": False,
            "ipsecUdpGlobalPort": 10002,
            "enableIpslaRuleOrchestration": True,
            "overwriteExistingTunnels": True,
            "autoReclassifyValues": 60,
            "enable": True,
            "resetAllFlows": False,
            "settings": {}
        }
        for i in range(1, 4):
            overlay_manager["settings"][str(i)] = {
                "admin": "up",
                "retryCount": 30,
                "dscp": "be",
                "autoMaxBandwidth": True,
                "mode": mode,
                "udpDestinationPort": 4163,
                "udpFlows": 256,
                "ipsecAntiReplayWindow": "1024",
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": ""
            }
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager)
        self.step.genInfo(res)

    def installSslCertificates(self):
        self.step.genStep('Add SSL Certificates: %s, %s on both appliances.' % (self.crt_file, self.key_file))
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.encode64File("/tmp/" + self.crt_file)
        json_data['isPfxCert'] = 'false'
        json_data['keyData'] = self.encode64File("/tmp/" + self.key_file)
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
        json_data['certificateData'] = self.encode64File(self.root_file)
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

    def encode64File(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read().encode("utf-8")).decode('ascii')
            self.step.genInfo(encoded_string)
            return encoded_string

    def configOptMap(self):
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

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByIPs(col=3, val=self.application_name, ips=[self.tga['datapath_ip'],self.tgb['datapath_ip']])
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

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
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

    def setUpOptimizingSaaSServices(self):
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

    def configureSaasCert(self, state = False):
        self.step.genInfo('Post the ssl CA certs by appliance %s API.')
        for sp in ["yes", "no"]:
            json_data_ssl = {"config":{"signing":{},"cert-substitution":state,"builtin_signing":True}}
            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePost(RestURL.SSLSUBSTITUTECERT, json_data_ssl, sp)
            assert_equal(resRes['value'], "Set successful.")

    def disableSaaSServices(self):
        self.step.genStep('Using CLI command to disable SaaS optimization on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas disable")
            sess.execute("write memory")

    def removeCertificates(self):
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

    def configSaasApp(self):
        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Cloud application config in appliance %s' % appName)
            for i in range(10):
                self.step.genStep('Loop [%s]----Get Cloud Application' % (i))
                allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, app)
                if allCloudRes != {} and 'application' in allCloudRes:
                    self.optionOffice365(allCloudRes, app)
                    break
                else:
                    self.step.genInfo('Wait for 1 seconds')
                    time.sleep(1)

    def waitForFlowsCount(self, count):
        for other_app in ["yes", "no"]:
            for i in range(100):
                flows = applianceGet(RestURL.FLOWS, other_app)['flows']
                if len(flows) <= count:
                    break
                else:
                    time.sleep(10)

    def getFlowDetailRestByApplication(self, col=17, val='2401', col2=27, val2='', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and val2.lower() in str(x[col2]).lower()]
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

    def optionOffice365(self, allCloudRes, app):
        self.step.genStep('Using Rest API to option application in optimization table')
        countFlag = 0
        for appNum in allCloudRes['application']:
            if allCloudRes['application'][appNum]['app_name'] in ["Office365", "Office365Exchange", "Office365Common", "Dropbox"]:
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

    def configRoute(self):
        self.spsessions[1].execute('route-map map1 10 comment ""')
        self.spsessions[1].execute('route-map map1 10 match matchstr application:%s*' % self.application_name)
        self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.getOverlayTunnelName(self.spsessions[1]))

    def configureInternalSubnet(self):
        self.step.genStep("Configure internal subnets")
        subnet_data = {
            "subnets": [
                (lab_credentials.get('ip_0449') + "/8"),
                (lab_credentials.get('ip_3021') + "/16")
            ]
        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, subnet_data)
        self.step.genInfo(res)
        time.sleep(5)

    def configInternetTrafficSNAT(self):
        internet_tunnel = "Passthrough_%s_%s" %(self.drive_data['wan_labels'][0], self.ol)
        self.getTunnelByOverlay(self.spsessions[0], internet_tunnel)
        self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s dir from-wan") % self.tb_para['WANEM_DPIP1'])
        self.spsessions[0].execute("interface tunnel %s nat-mode snat" % internet_tunnel)

    def getOverlayTunnelName(self, spsession):
        ret = spsession.execute("show tunnel summary")
        lines = ret.splitlines()
        for line in lines:
            if line.startswith("bondedTunnel"):
                fields = line.split()
                return fields[0]

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def uploadAndReplaceSslCertificates(self):
        self.step.genStep('Setting up SSL Signing Authority for SaaS by Rest API')
        json_data = {}
        json_data['certPassword'] = ""
        json_data['certificateData'] = self.encodeFile(self.crt_file)
        json_data['isPfxCert'] = 'false'
        json_data['keyData'] = self.encodeFile(self.key_file)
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

    def encodeFile(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read().encode("utf-8")).decode('ascii')
            self.step.genInfo(encoded_string)
            return encoded_string

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
            self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")
            #self.__removeCertificates()

            self.step.genStep('Remove Optimization policy on both appliances.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


