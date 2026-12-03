# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaIPsecTemp(unittest.TestCase):
    """
    Five Node Testbed in the following configuration
    TG1 - SP1 - WanEm - SP2 - TG2
    Steps of this template:
    1) Create IPSec Tunnel between SP1 and SP2
    2) Use the same coniguration on both ends (use the configuration as per the test cases shown below)
    3) Verify that tunnel come up
    4) Start traffic from TG1 to TG2
    5) Verify traffic flows without any Issues and there is no fragmenatation
    6) Start traffic from TG2 to TG1
    7) Verify that traffic flows in both direction without any issue and there is not fragmentation
    8) Verify IPSec attributes
    9) Change the attribute on one end to a different scheme (for example if attribue is SHA2-256 change it to SHA2-384 etc)
    10) Verify that tunnel state changes to down
    11) Verify that traffic stops flowing
    12) Change back to original
    13) Verify that tunnel state changes to up
    14) Verify that traffic starts flowing again
    15) Goto _spshell; issue command: kill `pidof racoon`
    17) Verify that tunnel doesn't go down and traffic doesn't stop

    author: xkong
    """
    def init(self):
        # IPSec Key default or IPSec Key Custom
        self.preshare_key = None
        # IPsec Anti-replay Window 1024 or 64 or auto or disable
        self.anti_replay = None
        # IPsec Authentication Algorithm: sha1 or sha2-256 or sha2-384 or sha2-512
        self.auth_algorithm = None
        # IPsec Encryption Algorithm：aes-256  or aes128 or auto
        self.crypto_algorithm = None
        self.new_preshare_key = None
        self.new_auth_algorithm = None
        self.new_crypto_algorithm = None

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.flowsCli = FlowsCli()
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        self.ports = self.drive_data['ports'][0]
        # IPSec tunnel
        self.mode = self.drive_data['mode'][0]
        self.isChangeAuthAlgorithm = False
        self.isChangeCryptoAlgorithm = False
        self.isChangePreshareKey = False
        # compare current appliance version
        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        #self.beyond815 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.1.5')
        self.preshare_key = "ecorg"
        self.init()

    #Create IPSec Tunnel between SP1 and SP2
    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new %s tunnel between appliances.' % self.mode)
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tgs[0]['app_ip'].strip() if i == 0 else self.tgs[1]['app_ip'].strip()
            remote_ip = self.tgs[1]['app_ip'].strip() if i == 0 else self.tgs[0]['app_ip'].strip()
            # Bug: VXOA-50049, if tunnel name contains '.', tunnel cannot be up
            #name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            name = "%s" % hostname
            tunnel_names.append(name)
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            if self.preshare_key == 'default':
                sess.execute("interface tunnel %s ipsec preshared-key \"\"" % (name))
            else:
                sess.execute("interface tunnel %s ipsec preshared-key %s" % (name, self.preshare_key))
            sess.execute("interface tunnel %s admin up" % name)
            sess.execute("interface tunnel %s %s enable" % (name, self.mode))

        return tunnel_names

    def systemVxoaIPsecTemp(self):
        self.__enableLocalSubnets()

        self.step.genStep("Create IPsec tunnels")
        self.tunnels = self.__createIPSecTunnels()

        #Use the configuration: IPSEC Tunnel with Authentication SHA1, Encryption Auto, IPSec Key Default, Anti-Replay Window 1024.
        self.__configIPSec()

        #Verify that tunnel state changes to up
        assert_true(self.__verifyTunnelStatus(self.drive_data['status'][0]))

        #ipsec_stat,Up - Active,yes,default
        self.__verifyIPSecStatusViaCLI()

        #Verify traffic flows without any Issues and there is no fragmenatationVerify that tunnel come up
        self.__verifyFlowOK()

        #only need to change on one end to cause a mismatch (#Change SHA1 to SHA2-384)
        self.__changeApplianceOneAttribute()

        '''
        # Disable this step for bug: https://jira.example.com/browse/VXOA-23842
        #Verify that tunnel state changes to down
        #assert_true(self.__verifyTunnelStatus(self.drive_data['status'][1]))
        #self.__verifyIPSecStatusViaCLI()

        #Verify that traffic stops flowing
        #self.step.genStep('Verify flow is stoped')
        #self.__verifyFlowNoOK(self.drive_data['fallback'][0])
        '''

        #Change back to original(#Change SHA2-384 to SHA1)
        self.__changeToOriginalApplianceOneAttribute()

        #Verify that tunnel state changes to up
        assert_true(self.__verifyTunnelStatus(self.drive_data['status'][0]))

        self.__verifyIPSecStatusViaCLI()

        #Verify that traffic starts flowing again
        self.__verifyFlowOK()

        #Goto _spshell; issue command: kill `pidof racoon`
        self.__gotoSpshellKillPidof()

        #Verify that tunnel doesn't go down and traffic doesn't stop
        self.step.genStep("Verify that tunnel doesn't go down and traffic doesn't stop")
        self.__verifyFlowOK()


    def __changeApplianceOneAttribute(self):
        if self.isChangePreshareKey:
            self.__changePreshareKey(self.preshare_key, self.new_preshare_key)
        elif self.isChangeAuthAlgorithm:
            self.__changeAuthAlgorithm(self.auth_algorithm, self.new_auth_algorithm)
        elif self.isChangeCryptoAlgorithm:
            self.__changeCryptoAlgorithm(self.crypto_algorithm, self.new_crypto_algorithm)
        else:
            pass

    def __changeToOriginalApplianceOneAttribute(self):
        if self.isChangePreshareKey:
            self.__changePreshareKey(self.new_preshare_key, self.preshare_key)
        elif self.isChangeAuthAlgorithm:
            self.__changeAuthAlgorithm(self.new_auth_algorithm, self.auth_algorithm)
        elif self.isChangeCryptoAlgorithm:
            self.__changeCryptoAlgorithm(self.new_crypto_algorithm, self.crypto_algorithm)
        else:
            pass

    def __changePreshareKey(self, presharedKey, newPresharedKey):
        self.step.genStep('Change tunnel %s IPsec Preshared Key from %s to %s' % (self.tunnels[0], presharedKey, newPresharedKey))
        #interface tunnel tunnel_12 ipsec enable preshared-key ""
        if newPresharedKey == 'default':
            self.spsessions[0].execute("interface tunnel %s ipsec preshared-key \"\" " % (self.tunnels[0]))
        else:
            self.spsessions[0].execute("interface tunnel %s ipsec preshared-key %s" % (self.tunnels[0], newPresharedKey))
        self.spsessions[0].execute("write memory")
        #time.sleep(8)

    def __changeAuthAlgorithm(self, authAlgorithm, newAuthAlgorithm):
        #Change SHA1 to SHA2-384a
        #only need to change on one end to cause a mismatch
        self.step.genStep('Change tunnel %s Authentication Algorithm from %s to %s' % (self.tunnels[0], authAlgorithm, newAuthAlgorithm))
        self.spsessions[0].execute("interface tunnel %s ipsec auth-algorithm %s" % (self.tunnels[0], newAuthAlgorithm))
        self.spsessions[0].execute("write memory")
        #time.sleep(8)


    def __changeCryptoAlgorithm(self, cryptoAlgorithm, newCryptoAlgorithm):
        #only need to change on one end to cause a mismatch
        self.step.genStep('Change tunnel %s rypto-algorithm from %s to %s' % (self.tunnels[0], cryptoAlgorithm, newCryptoAlgorithm))
        self.spsessions[0].execute("interface tunnel %s ipsec crypto-algorithm %s" % (self.tunnels[0], newCryptoAlgorithm))
        self.spsessions[0].execute("write memory")
        #time.sleep(8)

    # config IPSec attributes
    def __configIPSec(self):
        for i,sess in enumerate(self.spsessions):
            #time.sleep(2)
            self.step.genStep('Configure Tunnel Anti-replay Window (%s)' % self.sps[i]['mgmt_addr'])
            sess.execute("interface tunnel %s ipsec replay-check-window %s" % (self.tunnels[i], self.anti_replay))
            #time.sleep(2)
            self.step.genStep('Configure Tunnel auth-algorithm (%s)' % self.sps[i]['mgmt_addr'])
            sess.execute("interface tunnel %s ipsec auth-algorithm %s" % (self.tunnels[i], self.auth_algorithm))
            #time.sleep(2)
            self.step.genStep('Configure Tunnel crypto-algorithm  (%s)' % self.sps[i]['mgmt_addr'])
            sess.execute("interface tunnel %s ipsec crypto-algorithm %s" % (self.tunnels[i], self.crypto_algorithm))
            #time.sleep(2)
            '''
            IKE only supports VXOA-<redacted-ip>
            '''
            self.step.genStep('Configure Tunnel IKE auth-algorithm (%s)' % self.sps[i]['mgmt_addr'])
            sess.execute("interface tunnel %s ipsec ike-auth-algo %s" % (self.tunnels[i], self.auth_algorithm))
            # time.sleep(2)
            self.step.genStep('Configure Tunnel IKE crypto-algorithm  (%s)' % self.sps[i]['mgmt_addr'])
            sess.execute("interface tunnel %s ipsec ike-crypto-algo %s" % (self.tunnels[i], self.crypto_algorithm))
            sess.execute("write memory")
            #time.sleep(2)
        self.step.genInfo('Wait for 15w seconds.')
        time.sleep(15)

    def __verifyFlowOK(self):
        server = self.tgs[1]
        client = self.tgs[0]
        self.step.genStep('Verify flow table is empty')
        abortSendTrafficsByIperf(server, client)
        self.spsessions[0].execute("active-flows reset-all")
        assert_true(self.flowsCli.verifyFlowsCount(self.spsessions[0], 0, loops=30, ports=[self.ports]))
        self.step.genStep('Use the command: tunbug 717 to clear fragmentation statistics')
        self.__getTunbug(self.spsessions[0], 'clear')

        self.step.genStep('Send tcp traffic from %s to %s and verify flow [port:%s] is displayed ' % (
            client['name'], server['name'], self.ports))
        fName = "iperf_%s.out" % self.ports
        errName = "err_%s.out" % self.ports
        self.step.genInfo("nohup iperf -s -p %s &" % self.ports)
        self.step.genInfo("nohup iperf -c %s -p %s -t 90 > %s 2> %s" % (server['datapath_ip'], self.ports, fName, errName))
        server['tgsess'].execute("nohup iperf -s -p %s &" % self.ports)
        client['tgsess'].execute("nohup iperf -c %s -p %s -t 90 > %s 2> %s &" % (server['datapath_ip'], self.ports, fName, errName))
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)

        self.flowsCli.verifyFlowsCount(self.spsessions[0], 1, ports=[self.ports])
        self.__verifyFlowDetails(self.spsessions[0], self.tunnels[0])

        self.__verifyFlowIsNotFragmented(self.spsessions[0])

        self.__verifyIperfSession(fName, errName)

        self.step.genStep('Stop flow')
        server['tgsess'].execute("killall -9 iperf")

    def __verifyFlowDetails(self, session, tunnelName):
        flow = self.flowsCli.getFlows(session,ports=[self.ports])['Flows'][0]
        self.step.genInfo('Flow table: %s' % flow)
        actual_flow = [flow["protocol"], flow["tunnel"]]
        expect_flow = ['tcp',tunnelName]
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_equal(actual_flow, expect_flow)

    def __verifyFlowNoOK(self, fallback):
        self.step.genStep('Verify flow table is empty')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        assert_true(self.flowsCli.verifyFlowsCount(self.spsessions[0], 0, loops=50, ports=[self.ports]))
        self.step.genStep('Send tcp traffic and verify flow is pass-through')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.ports])
        #time.sleep(2)
        assert_true(self.flowsCli.verifyFlowsCount(self.spsessions[0], 1, ports=[self.ports]))
        self.__verifyFlowDetails(self.spsessions[0], fallback)
        self.step.genStep('Stop flow')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

    def __gotoSpshellKillPidof(self):
        #Goto _spshell; issue command: kill `pidof racoon`
        self.step.genStep('Goto _spshell; issue command: kill `pidof racoon`')
        for sess in self.spsessions:
            applianceCliToShell(sess)
            sess.execute("killall -9 racoon")
            #time.sleep(1)
            applianceShellToCli(sess)

    '''
      Tunnel Oper:         Up - Active
      IPSec Enabled:       yes
      IPSec Oper:          Healthy
      Total IPSec SAs:     in:1 out:1
      IPSec Auth:          sha256
      IPSec Encryption:    default
      Replay Window(bits): auto
    '''
    def __verifyIPSecStatusViaCLI(self):
        self.step.genStep('Waiting for 60 seconds, in order to make sure completely change the status and configuration')
        time.sleep(60)

        self.step.genStep('Verify IPSec attributes : Authentication, Encryption, Anti-Replay Window, IPSec Key')
        self.step.genInfo('Veirfy IPSec status')
        for num, spsession in enumerate(self.spsessions):
            beyond8200 = compareApplianceVersion(spsession, (lab_credentials.get('ip_0367')))
            beyond819 = compareApplianceVersion(spsession, "8.1.9")
            beyond9440 = compareApplianceVersion(spsession, (lab_credentials.get('ip_0436')))
            beyond9500 = compareApplianceVersion(spsession, (lab_credentials.get('ip_0439')))
            beyond9540 = compareApplianceVersion(spsession, (lab_credentials.get('ip_0443')))
            name = self.tunnels[num]
            cmd = "show tunnel %s ipsec status" % name
            # Execute command "show tunnel <tunnel_name> ipsec status"
            response = spsession.execute(cmd)
            info = self.__parseTunnelInfo(response)
            self.step.genInfo(info)

            ipsec_cmd = "show tunnel %s ipsec " % name
            ipsec_info = self.__parseTunnelIpsecInfo(spsession.execute(ipsec_cmd))
            self.step.genInfo(ipsec_info)

            #tunnel oper is down
            if info['Tunnel Oper'] == self.drive_data['status'][1] and self.beyond819 is False:
                assert_equal(info['IPSec Auth'], 'none')
                assert_equal(info['IPSec Encryption'], 'none')
                if num ==0 and self.isChangePreshareKey:
                    self.__verifyIpsecKey(spsession, self.new_preshare_key)
                else:
                    self.__verifyIpsecKey(spsession, self.preshare_key)
            else:
                if self.auth_algorithm == "sha1":
                    self.step.genInfo('Authentication algorithm: %s' % ipsec_info['Authentication algorithm'])
                    self.step.genInfo('auth_algorithm: %s' % self.auth_algorithm)
                    if self.beyond9200:
                        # VXOA-62473 auth will be none if encryption algorithms are aes128gcm16 or aes256gcm16
                        if info['IPSec Encryption'] in ['aes256gcm16', 'aes128gcm16']:
                            assert_equal(info['IPSec Auth'], 'none')
                        else:
                            assert_equal(info['IPSec Auth'], self.auth_algorithm)
                    else:
                        assert_equal(info['IPSec Auth'], self.auth_algorithm)

                else:
                    self.step.genInfo('Authentication algorithm: %s' % ipsec_info['Authentication algorithm'])
                    self.step.genInfo('auth_algorithm: %s' % self.auth_algorithm)
                    assert_equal(ipsec_info['Authentication algorithm'], self.auth_algorithm)
                self.__verifyIpsecKey(spsession, self.preshare_key)
                # for the crypto_algorithm default == auto
                if self.crypto_algorithm == 'default':
                    self.step.genInfo('Cryptographic algorithm: %s' % ipsec_info['Cryptographic algorithm'])
                    self.step.genInfo('crypto_algorithm: %s' % self.crypto_algorithm)
                    self.step.genInfo('IPSec Encryption: %s' % info['IPSec Encryption'])

                    if (beyond9440 and not beyond9500) or beyond9540:
                        assert_equal(ipsec_info['Cryptographic algorithm'], "aes 256 or 128 gcm or cbc")
                    elif self.beyond8200:
                        assert_equal(ipsec_info['Cryptographic algorithm'], self.crypto_algorithm)
                    else:
                        assert_true(self.drive_data['crypto_algorithm'][1] in ipsec_info['Cryptographic algorithm'] or
                                    info['IPSec Encryption'] == self.drive_data['crypto_algorithm'][1] or
                                    ipsec_info['Cryptographic algorithm'] == self.crypto_algorithm)
                else:
                    self.step.genInfo('Cryptographic algorithm: %s' % ipsec_info['Cryptographic algorithm'])
                    self.step.genInfo('crypto_algorithm: %s' % self.crypto_algorithm)
                    assert_equal(ipsec_info['Cryptographic algorithm'], self.crypto_algorithm)
            assert_equal(info['Replay Window(bits)'], self.anti_replay)

    def __parseTunnelInfo(self, response):
        # Return tunnel info in this form:
        # {'IPSec Enabled': 'yes', 'IPSec Oper': 'Healthy', 'IPSec Key Size': '256 bits', 'Tunnel Oper': 'Up - Active', 'Replay Window(bits)': '1024'}
        tunnel = {}
        if re.findall(r'Tunnel(.*)ipsec state', response):
            response = response.split('\n')
            for item in response:
                items = item.split(':')
                if len(items) == 2:
                    tunnel[items[0].strip()] = items[1].strip()
                else: continue
        return tunnel

    def __parseTunnelIpsecInfo(self, response):
        # Return tunnel info in this form:
        # {'IPSec Enabled': 'yes', 'IPSec Oper': 'Healthy', 'IPSec Key Size': '256 bits', 'Tunnel Oper': 'Up - Active', 'Replay Window(bits)': '1024'}
        tunnel = {}
        if re.findall(r'Tunnel(.*)ipsec configuration', response):
            response = response.split('\n')
            for item in response:
                items = item.split(':')
                if len(items) == 2:
                    tunnel[items[0].strip()] = items[1].strip()
                else: continue
        return tunnel

    def __verifyTunnelStatus(self, status):
        for i in range(30):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'].lower() == status.lower():
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def __verifyFlowIsNotFragmented(self, session):
        self.step.genStep("Use the command: tunbug 712 to verify flow is not fragmented")
        tunbugResponse = self.__getTunbug(session, 'stats')
        cliList = tunbugResponse.split('\r\n')
        retVal = 0
        for line in  cliList:
            if "Fragment entries (total)     :" in line:
                retVal += int(re.findall(r'\d+', line)[0])
            if "Fragment packets (total)     :" in line:
                retVal += int(re.findall(r'\d+', line)[0])
            if "Fragment entries (current)   :" in line:
                retVal += int(re.findall(r'\d+', line)[0])
            if "Fragment packets (current)   :" in line:
                retVal += int(re.findall(r'\d+', line)[0])
        assert_equal(retVal,0)

    def __getTunbug(self, sp_sess, mode='stats'):
        # tunbug 712 test that flow is not fragmented
        # tunbug 717 Clear fragmentation statistics
        retVal = 0
        try:
            if mode == 'stats':
                msg = 'tunbug 712'
                retVal = sp_sess.execute(msg)
                #time.sleep(8)
            elif mode == 'clear':
                msg = 'tunbug 717'
                retVal = sp_sess.execute(msg)
                #time.sleep(8)
            else:
                msg = 'invalid mode'
                self.step.genInfo(msg)
        finally:
            self.step.genInfo(msg)
            self.step.genInfo('{0} {1} done'.format(msg, mode))
        return retVal

    def __getIpsecKeyConfigInfo(self, session):
        self.step.genStep('Get IPSec Key information for each appliance')
        beyond8200 = compareApplianceVersion(session, (lab_credentials.get('ip_0367')))
        beyond8300 = compareApplianceVersion(session, (lab_credentials.get('ip_0369')))
        beyond9400 = compareApplianceVersion(session, (lab_credentials.get('ip_0429')))
        beyond9600 = compareApplianceVersion(session, (lab_credentials.get('ip_0444')))

        if beyond9400:
            self.step.genInfo(("Current version is above " + lab_credentials.get('ip_0429')))
            applianceCliToShell(session)
            moreResult = session.execute("cat /var/opt/tms/certificates/swanctl.conf | grep secret")
            applianceShellToCli(session)
            if beyond9600:
                keyStr = re.findall(r'secret =+\s*"(.*)"', moreResult)[0].strip()
            else:
                keyStr = re.findall(r'secret =+(.*)', moreResult)[0].strip()
        elif beyond8300:
            self.step.genInfo(("Current version is above " + lab_credentials.get('ip_0367')))
            applianceCliToShell(session)
            moreResult = session.execute("cat /etc/swanctl/conf.d/swanctl.conf | grep secret")
            applianceShellToCli(session)
            keyStr = re.findall(r'secret =+(.*)', moreResult)[0].strip()
        elif beyond8200:
            self.step.genInfo(("Current version is above " + lab_credentials.get('ip_0367')))
            applianceCliToShell(session)
            moreResult = session.execute("cat /etc/ipsec/swanctl/swanctl.conf | grep secret")
            applianceShellToCli(session)
            keyStr = re.findall(r'secret =+(.*)',moreResult)[0].strip()
        else:
            self.step.genInfo(("Current version is below " + lab_credentials.get('ip_0367')))
            applianceCliToShell(session)
            moreResult = session.execute("more /etc/racoon/psk.txt")
            applianceShellToCli(session)
            #time.sleep(2)
            lineList = moreResult.split('\r\n')
            keyStr = lineList[-1].split("\t")[1]
        return keyStr

    def __verifyIpsecKey(self, session,verifyKeyValue):
        self.step.genStep('Verify IPSec Key is %s'%(verifyKeyValue))
        keyStr = self.__getIpsecKeyConfigInfo(session)
        self.step.genInfo('The actual IPSec key is '+ keyStr)
        #VXA IPsec Key from Custom change to Default
        if verifyKeyValue == "default":
            assert_true(keyStr in ['*', 'ecorg','"*"','"ecorg"'])
        else:
            assert_true(verifyKeyValue in keyStr)
        # Print all log information
        self.spsessions[0].execute('no cli session paging enable')
        #time.sleep(1)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        #self.step.genInfo("Sleep 10 seconds.")
        #time.sleep(10)

    def __verifyIperfSession(self, filename, errorname):
        self.step.genStep("Check the iperf session is error free")
        for i in range(4):
            response = self.tgs[0]['tgsess'].execute("ps aux | grep iperf")
            self.step.genInfo(response)
            if "iperf -c" not in response:
                self.tgs[0]['tgsess'].execute("cat %s" % filename)
                output = self.tgs[0]['tgsess'].execute("cat %s" % errorname)
                self.step.genInfo(output)
                assert_true("failed" not in output)
                assert_true("error" not in output)
                return True
            else:
                time.sleep(10)
        return False

    def tearDown(self):
        try:
            self.step.genStep("Abort the traffics generated by iperf")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            #self.__enableLocalSubnets('disable')
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
