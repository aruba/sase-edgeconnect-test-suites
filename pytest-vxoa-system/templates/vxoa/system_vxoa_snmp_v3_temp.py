# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

class SystemVxoaSNMPV3Temp(unittest.TestCase):
    """
    Steps of this template:
    1) Add SNMPV3 users
    2) Add SNMPV3 traps
    3) Verify snmpset
    4) Verify snmpget
    5) Verify snmpwalk
    author: xkong
    """
    def init(self):
        self.auth_type = None
        self.pri_type = None
        self.auth_pw = None
        self.pri_pw = None
        self.userName = None
        self.snmpTrapRec = None
        #Config SNMP v3 user,we need change the password from "<redacted>" to "0x95df7d7034377d81a08945bef4c002af0f139c9c"
        self.auth_pw_encipher = None
        self.pri_pw_encipher = None

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.hostIP = self.sps[0]
        self.rHostIP = self.sps[1]
        self.sp_name = self.hostIP["name"].upper()
        self.commStr = self.drive_data['commStr'][0]
        self.isNeedSNMPV3WalkFail = False
        self.isNeedSNMPV1V2WalkFail = False
        self.isSendTrapAlarmFail = False
        self.isNeedSNMPTrapsFail = False
        self.isNeedAddSNMPV3Trap = False
        self.isNeedUpgradeAppliance = False

        self.orig_version = ApMgmGlobals.getApVer()
        self.tb = GmsTestGlobals.getTestbed().name
        self.image_url = "http://mi3/builds/releases/%s/image-%s.zip" #"http://mi3/builds/releases/<redacted-ip>_64948/image-<redacted-ip>_64948.zip"
        self.test_version = (lab_credentials.get('ip_0262') + "_62228")

        self.init()
        self.snmpTrapRec_sess = session.Traffic_Generator({'mgmt_addr':self.snmpTrapRec[0], 'login':self.snmpTrapRec[1], 'password':self.snmpTrapRec[2]})
        self.spsessions[0].execute('snmp-server enable')
        self.spsessions[0].execute('write memory')

    def __changePrivayType(self):
        #For command snmpget,snmpset and snmpwalk,the privacy type should be des or aes
        #privacy type is not "des",eg: aes-128
        self.privacyType = self.pri_type
        if self.pri_type == self.drive_data ['pri_type'][0]:
            self.privacyType = "aes"

    def systemVxoaSNMPV3Temp(self):
        pass

    def addSNMPV3User(self):
        self.step.genStep("Use CLI command to configure SNMPv3 user %s with auth %s privacy %s" % (self.userName, self.auth_type, self.pri_type))
        self.spsessions[0].execute('snmp-server user %s v3 enable' % (self.userName))
        #snmp-server user admin v3 encrypted auth sha auth_pw priv des pri_pw
        self.spsessions[0].execute('snmp-server user {0} v3 encrypted auth {1} {2} priv {3} {4}'.format(self.userName, self.auth_type, self.auth_pw_encipher, self.pri_type, self.pri_pw_encipher))
        self.spsessions[0].execute('write memory')
        time.sleep(6)

    def enableSNMPV1V2(self):
        self.step.genStep("Use CLI command to enable SNMPv1v2" )
        self.spsessions[0].execute('snmp-server community public')
        self.spsessions[0].execute('write memory')
        time.sleep(2)

    def disableSNMPV1V2(self):
        self.step.genStep("Use CLI command to disable SNMPv1v2" )
        self.spsessions[0].execute('snmp-server community *** ro')
        self.spsessions[0].execute('write memory')
        time.sleep(2)

    def disableSNMPV3Trap(self, snmpHost):
        self.step.genStep("Use CLI command to disable SNMPv3 trap" )
        self.spsessions[0].execute('snmp-server host %s disable' % (snmpHost))
        self.spsessions[0].execute('write memory')
        time.sleep(2)

    def addSNMPTrap(self,snmpHost, snmpVersion, userName, commStr):
        self.step.genStep("Use CLI command to add SNMP traps: snmpHost %s snmpVersion %s userName %s" % (snmpHost, snmpVersion,userName))
        if snmpVersion == '3':
            self.spsessions[0].execute('snmp-server host %s traps version %s %s' % (snmpHost, snmpVersion, userName))
        else:
            self.spsessions[0].execute('snmp-server host %s traps version %s %s' % (snmpHost, snmpVersion, commStr))
        self.spsessions[0].execute('write memory')
        time.sleep(6)

    def snmp_v3_get(self):
        self.__changePrivayType()
        self.step.genStep("Verify command snmpget")
        #SNMP-USER-BASED-SM-MIB::usmUserAuthProtocol."..];.0"."admin" = OID: SNMP-USER-BASED-SM-MIB::usmHMACMD5AuthProtocol
        #snmpget -v 3 -u myuser -l authNoPriv -a MD5 -A my_password localhost sysUpTime.0
        getCmd = "snmpget -v 3 -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5} SNMPv2-MIB::sysDescr.0"\
            .format(self.userName, self.auth_type, self.auth_pw, self.privacyType, self.pri_pw, self.hostIP['mgmt_addr'])
        self.step.genInfo(getCmd)
        sResp = self.snmpTrapRec_sess.execute(getCmd)
        self.step.genInfo('SNMP get info {}'.format(sResp))
        #Linux SEL4-VX1000A <redacted-ip>-rc1 #1 VXOA <redacted-ip>_60045 SMP Mon Jun 6 13:24:57 PDT 2016 x86_64
        self.vxoa_beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        if self.vxoa_beyond9600:
            assert_true('HPE Aruba Networking EC SD-WAN' in sResp)
        else:
            assert_true(self.sp_name in sResp)

    def snmp_v3_walk(self):
        self.__changePrivayType()
        # snmpwalk -v 3 -u admin -a md5 -A <redacted> -x des -X <redacted> -l authPriv <redacted-ip> .1
        self.step.genStep("Send command snmpwalk")
        walkCmd = "snmpwalk -v 3 -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5} .1|wc -l".format(self.userName, self.auth_type, self.auth_pw, self.privacyType.upper(), self.pri_pw, self.hostIP['mgmt_addr'])
        self.step.genInfo(walkCmd)
        sResp = self.snmpTrapRec_sess.execute(walkCmd)
        if self.isNeedSNMPV3WalkFail:
            lines = sResp.split("\r\n")
            assert_true(int(lines[-1]) == 0)
        else:
            self.step.genInfo('SNMP get info {}'.format(int(sResp)))
            assert_true(int(sResp) >= 100)

    def snmp_v3_set(self):
        self.__changePrivayType()
        self.step.genStep("Verify command snmpset")
        # snmpset -v 3 -n "" -u admin -a md5 -A <redacted> -x des -X <redacted> -l authPriv <redacted-ip> SNMPv2-MIB::sysContact.0 s "test"
        setCmd = 'snmpset -v 3 -n "" -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5} SNMPv2-MIB::sysContact.0 s "%s"'\
            .format(self.userName, self.auth_type, self.auth_pw, self.privacyType, self.pri_pw, self.hostIP['mgmt_addr'])
        newContact = genRandomChar('alphabet', 8)
        self.step.genInfo(setCmd % newContact)
        setVal = self.snmpTrapRec_sess.execute(setCmd % newContact)

        getCmd = "snmpget -v 3 -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5} SNMPv2-MIB::sysContact.0"\
            .format(self.userName, self.auth_type, self.auth_pw, self.privacyType, self.pri_pw, self.hostIP['mgmt_addr'])
        self.step.genInfo(getCmd)
        getVal = self.snmpTrapRec_sess.execute(getCmd)
        self.step.genInfo('SNMP get info {}'.format(getVal))

        origVal = 'Unknown'
        self.step.genInfo(setCmd % origVal)
        self.snmpTrapRec_sess.execute(setCmd % origVal)

        self.vxoa_beyond9300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0422')))
        if self.vxoa_beyond9300:
            self.step.genStep(("SNMP set is diabled from " + lab_credentials.get('ip_0422') + " and onwards, Hence set should not go through and fails as Unknown"))
            assert_true("Unknown" in getVal)
            assert_false(newContact in getVal)
        else:
            assert_true(newContact in getVal)

    def getEngineID(self):
        self.step.genStep("Get Engine ID from applance A")
        enginStr = self.spsessions[0].execute('show snmp engineID')
        time.sleep(2)
        #Local SNMP engineID: 0x80005d3b04303030433239383934303635
        engine_id = ""
        if "Local SNMP engineID:" in enginStr:
             engine_id = enginStr.split(":")[1].strip()
             self.step.genInfo("The Engine ID is : " + engine_id)
        return engine_id

    def __addSNMPV3TrapInfo(self):
        self.isNeedAddSNMPV3Trap = True
        #createUser -e  0x80005d3b04303030633239373734323634 admin SHA <redacted> DES <redacted>
        #authUser log admin priv
        self.step.genStep("Add the information of snmpv3 user into file snmptrapd.conf")
        self.__changePrivayType()
        authCommunity = "authCommunity log public "
        #createUser -e 0x0102030405 myuser SHA mypassword DES myotherpassword
        authNSMPV3 = "createUser -e "+self.getEngineID()+" "+self.userName+" "+self.auth_type.upper()+" "+self.auth_pw+" "+self.privacyType.upper()+" "+self.pri_pw
        authUser = "authUser log " + self.userName + " " + "priv"
        userContent = authCommunity + "\n" + authNSMPV3 + "\n" + authUser
        self.step.genInfo("The information of snmp v3 user : %s" % userContent)

        self.snmpTrapRec_sess.execute("sudo chmod 777 /etc/snmp/snmptrapd.conf")
        self.snmpTrapRec_sess.execute("sudo echo -e '%s' > /etc/snmp/snmptrapd.conf" % userContent)

        #self.snmpTrapRec_sess.execute("service snmptrapd restart")
        self.step.genInfo("Restart service snmptrapd")
        self.snmpTrapRec_sess.execute("sudo systemctl restart snmptrapd")
        time.sleep(20)

        recRet = self.snmpTrapRec_sess.execute("cat /etc/snmp/snmptrapd.conf")
        self.step.genInfo('After restarting the snmptrapd.conf: %s.' % recRet)

    def snmp_v3_trap(self):
        self.__addSNMPV3TrapInfo()
        self.snmp_trap()

    def snmp_trap(self):
        #self.snmpVersion = '1'
        # Bring down and up the remote appliance interface
        retVal = 0
        if self.isNeedAddSNMPV3Trap == False:
            self.step.genStep("Modify /etc/snmp/snmptrapd.conf to clear the snmpv3 traps information")
            self.restoreSNMPV3TrapInfo()
        self.step.genStep("Use CLI command to clear snmptrapd log")
        self.snmpTrapRec_sess.execute("> /var/log/snmptrapd.log")
        time.sleep(10)
        tunRemote = getTunnelInfo(self.spsessions[1])['name']
        if compareApplianceVersion(self.spsessions[1], '9.6.0'):
            tunRemote = self.getTunnelInfo_new(self.spsessions[1])['name']
        if compareApplianceVersion(self.spsessions[1],'8.3.0') and '(' in tunRemote:
            tunRemote = re.findall('(.*)\(', tunRemote)[0]
        cliRet = self.spsessions[1].execute('interface tunnel {} admin down'.format(tunRemote))
        self.step.genInfo('Sleep 15 seconds to waiting for tunnel down')
        time.sleep(15)

        var=10
        while var>0:
            # now read the log file for the trap message
            self.spsessions[0].execute("no cli session paging enable")
            # self.spsessions[0].execute("terminal length 1200")
            cliRet = self.spsessions[0].execute('show log matching snmp.INFO')
            # time.sleep(5)
            cliList = cliRet.split('\r\n')[-100:]
            # Oct 31 21:45:42 2014 EKUNDEL-VX3000 snmpd[1916]: [snmp.INFO]: Sending trap from event /cn/alarms/events/alarm_change
            # Nov  5 15:19:11 2014 AMOEIN-VX2000A mgmtd[1836]: TID 139744476948240: [mgmtd.INFO]: ACTION: [1] match/1/pattern = /snmp/traps/** (string)',
            cnt = 0
            for item in reversed(cliList):
                match = re.search(r"Sending trap from event /cn/alarms/events/alarm_change", item)
                if match:
                    retVal = 1
                    break
                # don't search too far from the eof
                if cnt > 99:
                    break
                cnt += 1
            self.step.genInfo('SNMP trap info {}'.format(item))
            var=var-1
            if retVal==1:
                break


        cliRet = self.spsessions[1].execute('interface tunnel {} admin up'.format(tunRemote))
        self.step.genInfo('Sleep 60 seconds to waiting for tunnel up')
        time.sleep(60)


        if self.isSendTrapAlarmFail == True:
            assert_false(retVal)
        else:
            assert_true(retVal)
        recRet = self.snmpTrapRec_sess.execute("cat /var/log/snmptrapd.log")
        self.step.genInfo('recRet: %s' % recRet)
        self.step.genInfo('isNeedSNMPTrapsFail: %s' % self.isNeedSNMPTrapsFail)
        tunLocal = getTunnelInfo(self.spsessions[0])['name']
        if compareApplianceVersion(self.spsessions[0], '9.6.0'):
            tunLocal = self.getTunnelInfo_new(self.spsessions[0])['name']
        if compareApplianceVersion(self.spsessions[0],'8.3.0') and '(' in tunLocal:
            tunLocal = re.findall('(.*)\(', tunLocal)[0]
        self.step.genInfo('tunLocal: %s' % tunLocal)
        logSnmptrapd = self.snmpTrapRec_sess.execute("cat /var/log/snmptrapd.log | grep '%s'" % tunLocal)
        self.step.genInfo('/var/log/snmptrapd.log & grep tunLocal: %s.' % logSnmptrapd)
        if self.isNeedSNMPTrapsFail:
            assert_true(tunLocal not in recRet and "Tunnel state is Down" not in recRet)
        else:
            assert_true(tunLocal in recRet and "Tunnel state is Down" in recRet)

    def snmp_v1_walk(self):
        #TCP-MIB::tcpConnLocalPort.127.0.0.1.1001.0.0.0.0.0 = INTEGER: 1001
        self.step.genStep("Verify command snmpwalk -v 1")
        sResp = self.snmpTrapRec_sess.execute("snmpwalk -v 1 -c public {}|wc -l".format(self.hostIP['mgmt_addr']))
        self.step.genInfo('SNMP V1 walk items {}'.format(sResp))
        if self.isNeedSNMPV1V2WalkFail:
            lines = sResp.split("\r\n")
            assert_true(int(lines[-1]) == 0)
        else:
            wLen = int(sResp)
            assert_true(wLen >= 100)

    def snmp_v2_walk(self):
        #TCP-MIB::tcpConnLocalPort.127.0.0.1.1001.0.0.0.0.0 = INTEGER: 1001
        self.step.genStep("Verify command snmpwalk -v 2c")
        sResp = self.snmpTrapRec_sess.execute("snmpwalk -v 2c -c public {}|wc -l".format(self.hostIP['mgmt_addr']))
        self.step.genInfo('SNMP V2 walk items {}'.format(sResp))
        if self.isNeedSNMPV1V2WalkFail:
            lines = sResp.split("\r\n")
            assert_true(int(lines[-1]) == 0)
        else:
            wLen = int(sResp)
            assert_true(wLen >= 100)

    def snmp_v1_get(self):
        # snmpget -v 1 -c public <redacted-ip> SNMPv2-MIB::sysDescr.0
        sResp = self.snmpTrapRec_sess.execute(
            "snmpget -v 1 -c public {} SNMPv2-MIB::sysDescr.0".format(self.hostIP['mgmt_addr']))
        self.step.genInfo('SNMP get info {}'.format(sResp)) #SNMPv2-MIB::sysDescr.0 = STRING: HPE Aruba Networking EC SD-WAN Model: ECV, Build: ECOS 0.0.0.0_104749
        self.vxoa_beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        if self.vxoa_beyond9600:
            assert_true('HPE Aruba Networking EC SD-WAN' in sResp)
        else:
            assert_true('Ecorg Systems' in sResp)

    def snmp_v2_get(self):
        retVal = 0
        sResp = self.snmpTrapRec_sess.execute(
            "snmpget -v 1 -c public {} SNMPv2-MIB::sysName.0".format(self.hostIP['mgmt_addr']))
        retVal = sResp.split()[3]
        self.step.genInfo('SNMP get info {}'.format(sResp))
        assert_equal(retVal, self.sp_name)

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove snmp-server host and v3 user")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('no snmp-server enable')
        self.spsessions[0].execute('write memory')
        time.sleep(6)

    def restoreSNMPV3TrapInfo(self):
        #createUser -e  0x80005d3b04303030633239373734323634 admin SHA <redacted> DES <redacted>
        #authUser log admin priv
        self.step.genInfo("Configure original snmptrapd.conf")

        userContent = "authCommunity log public"
        self.step.genInfo("The information of snmp v3 user : %s" % userContent)

        self.snmpTrapRec_sess.execute("sudo chmod 777 /etc/snmp/snmptrapd.conf")
        self.snmpTrapRec_sess.execute("sudo echo -e '%s' > /etc/snmp/snmptrapd.conf" % userContent)

        #self.snmpTrapRec_sess.execute("service snmptrapd restart")
        self.step.genInfo("Restart service snmptrapd")
        self.snmpTrapRec_sess.execute("sudo systemctl restart snmptrapd")
        time.sleep(60)

        recRet = self.snmpTrapRec_sess.execute("cat /etc/snmp/snmptrapd.conf")
        self.step.genInfo('After restarting the snmptrapd.conf: %s.' % recRet)

    def verifySNMPV3WalkOK(self):
        self.step.genStep("Verify snmp v3 walk successfully")
        self.isNeedSNMPV3WalkFail = False
        self.snmp_v3_walk()

    def upgradeApplianceAndSaveDBData(self):
        for session in self.spsessions:
            #self.__installImage("<redacted-ip>_60559",session)
            self.__installImage(self.orig_version,session)
            self.__rebootAppliance(session)


    def __installImage(self, image, spssession):
        self.step.genStep("Image '%s' will be installed." % image)
        spssession.execute("image boot next")
        cliRet = spssession.execute('image install %s' % (self.image_url % (image,image)))
        if "in progress" in cliRet:
            self.step.genInfo('Download and Install in progress.')

        self.step.genStep('Wait 15 seconds to check if download is happening.')
        time.sleep(5)
        cnt = 0
        while cnt < 20:
            time.sleep(10)
            cliRet = spssession.execute('show image status')
            cnt += 1
            if "The image file is not found" in cliRet:
                self.step.genInfo("The image file is not found.")
                return False
            elif not 'Downloading' in cliRet:
                self.step.genInfo('Download done.')
                break
            else:
                self.step.genInfo('Download status check attempt %s.' % cnt)

        if cnt == 20:
            return False

        self.step.genStep('Wait 25 seconds to check if install is happening.')
        cnt = 0
        time.sleep(15)
        while cnt < 20:
            time.sleep(10)
            cliRet = spssession.execute('show image')
            cnt += 1
            if not 'ERROR' in cliRet:
                self.step.genInfo('Install done.')
                break
            else:
                self.step.genInfo('Install status check attempt %s.' % cnt)

        if cnt == 20:
            return False
        else:
            return True

    def __rebootAppliance(self, spssession):
        try:
            spssession.execute('write memory')
            self.step.genInfo(spssession.execute("reboot"))
            time.sleep(2)
        except Exception as e:
            pass
        session.waitForAppliancesToReboot([spssession])
        time.sleep(20)

    def __getCurrentVersion(self, session, sps):
        """
        Get current appliance version.
        """
        response = session.execute("show version concise")
        version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % (version))
        return version

    def verifyAppliancesVersion(self, expected, message=None):
        self.spsessions[0].close()
        self.spsessions[1].close()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for i,session in enumerate(self.spsessions):
             self.step.genStep('Verify appliance is installed correctly - expected version %s' % (expected))
             actual = self.__getCurrentVersion(session, self.sps[i])
             assert_equal(actual, expected)

    def __checkApplianceVersionIsOld(self):
        for i,session in enumerate(self.spsessions):
            currentVersion = self.__getCurrentVersion(session, self.sps[i])
            if currentVersion != self.orig_version:
                self.step.genStep('Restore all appliances to the latest version.')
                UpgradeAppliance.upgrade_func(session, self.orig_version, self.image_url % (self.orig_version,self.orig_version))

    def verifySNMPV3UserExist(self):
        self.step.genStep("Use CLI command to search SNMPv3 user")
        self.spsessions[0].execute('no cli session paging enable')
        sResp = self.spsessions[0].execute('show running-config full')
        assert_true('snmp-server user %s' % self.userName in sResp)

    def getTunnelInfo_new(self,spsession, tunnel=None):
        """
        Get Tunnel information from appliance cli
        spsession: session connected to appliance
        return: a dict of tunnel data
        """
        if tunnel is not None:
            cmd = "show tunnel %s" % tunnel
        else:
            cmd = "show tunnel"
        spsession.execute("no cli session paging enable")
        response = spsession.execute(cmd)
        tunnel = {}
        if not re.findall(r'Tunnel(.*)state', response):
            return tunnel
        tunnel['name'] = re.findall(r'Tunnel(.*)state', response)[-1].strip()
        tunnel['name'] = str.split(tunnel['name'], "(")[0]
        response = response.split('\n')
        for item in response:
            items = item.split(':')
            if len(items) == 2 and items[0].strip() not in list(tunnel.keys()):
                tunnel[items[0].strip()] = items[1].strip()
            else:
                continue
        logging.info("Tunnel %s info: \n%s" % (tunnel['name'], tunnel))
        return tunnel


    def tearDown(self):
        try:
            self.removeSNMPConfig()
            if self.isNeedAddSNMPV3Trap:
                self.restoreSNMPV3TrapInfo()
            if self.isNeedUpgradeAppliance:
                self.__checkApplianceVersionIsOld()
            self.step.genStep("Close spa, spb and SNMP")
            self.spsessions[0].close()
            self.spsessions[1].close()
            self.snmpTrapRec_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
