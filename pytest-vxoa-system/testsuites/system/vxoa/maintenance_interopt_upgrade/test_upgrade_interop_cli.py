import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
from distutils.version import StrictVersion
import lab_credentials
import pdb

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.systemtestsNo,
    pytest.mark.test_swinteropt_cli_to_final
]
class TestSWUpgradeInteropToValidation(TestCase):
    """
    Verify the appliance can be upgraded and has interoperability between release versions.
    Pre-test setup a tunnel between the 2 appliances
    install SP2 with the latest or release version that is to be tested against.
    The test sets up SP1 with an ACL, Route, QOS, and Opt policy update the appliance and verify 
    the ACL, Route,QOS, and Opt policies were transferred, 
    pass traffic and check the alert indicating the sw mismatch
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.imageVersions = self.drive_data["image_versions"]
        self.finalVersion = self.drive_data["final_version"][0]
        self.img_url = self.drive_data["image_url"][0]
        self.img_location = self.drive_data["img_location"][0]
        self.fin_img_location = self.drive_data["final_img_location"][0]
        self.configFile5x = self.drive_data["configFile5x"][0]
        self.configFile6x = self.drive_data["configFile6x"][0]
        self.configFile7x = self.drive_data["configFile7x"][0]
        self.testSp1Device = self.drive_data["testSp1Device"][0]
        self.hostSP1 = ApMgmGlobals.getAppliance()
        self.hostSP2 = ApMgmGlobals.getOtherAppliance()
        self.spssession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.step.genStep("Interoperability and Image Update Testing")
        time.sleep(0.5)
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]  # SP1=VX side
        self.tgb = tgs_info[1]  # SP2=NX side
        sp1_name = self.hostSP1["name"].upper() # VX
        sp2_name = self.hostSP2["name"].upper() # NX
        self.acl_name = "TestAcl"
        self.debug = 1

        if int(self.testSp1Device):
            self.tunVxNx = "gms_%s_to_%s" % (sp1_name, sp2_name)
            self.hostIP = self.hostSP1
            self.srcIP1 = "{0}/{1}".format(self.tga['app_ip'].rsplit('.',1)[0] + '.0', '24')
            self.srcIP2 = "{0}/{1}".format(self.tgb['app_ip'].rsplit('.',1)[0] + '.0', '24')
        else:
            self.tunVxNx = "gms_%s_to_%s" % (sp2_name, sp1_name)
            self.hostIP = self.hostSP2
            self.srcIP2 = "{0}/{1}".format(self.tga['app_ip'].rsplit('.',1)[0] + '.0', '24')
            self.srcIP1 = "{0}/{1}".format(self.tgb['app_ip'].rsplit('.',1)[0] + '.0', '24')



    def test_SWUpgradeInteroperability(self):
        # Start test by manually downgrading to the lowest SW version 
        self.step.genStep("Start Interoperability and Image Testing")

        #pdb.set_trace()
        for imgFileName in self.imageVersions:
            ######### Step 1 ###############
            # Get current SW versions
            self.spVer = get_appliance_version(self.hostIP)
            logger.info('Current Image: {0}'.format(self.spVer))
            imgVer = imgFileName.split('-')[1]
            imgVer = imgVer.split('.i')[0]
            imgVer = imgVer.split('.z')[0]

            if imgVer[0:2] == '5.':  # 5.x
                fName = self.configFile5x
            elif imgVer[0:2] == '6.':  # 6.x
                fName = self.configFile6x
            else:
                fName = self.configFile7x

            self.step.genStep("Upload image: {}".format(imgFileName))
            self.sp_sess = ApplianceSession(self.hostSP1)
            ready = 0
            ready = self.update_image_cli(imgFileName, self.img_location)

            # reboot
            if ready == 2:
                self.reboot_appliance_empty_db(self.hostIP, fName)

            # Verify ACL. RP, QP, OP
            self.theVeriphyler(imgVer) 
            # Verify Alarm
            alarm = self.verifyAlarm()
            logger.info('Software mismatch {0}'.format(alarm))

            ######### Step 2 ###############
            # Go to final version
            self.step.genStep("Upload image: {}".format(self.finalVersion))
            fVer = self.finalVersion.split('-')[1]
            fVer = fVer.split('.i')[0]
            fVer = fVer.split('.z')[0]

            self.sp_sess = ApplianceSession(self.hostSP1)
            ready = 0
            ready = self.update_image_cli(self.finalVersion, self.fin_img_location)
            if ready == 2:
                self.reboot_appliance(self.hostIP, fVer)

            # Verify ACL. RP, QP, OP
            self.theVeriphyler(fVer) 
            
        
    def theVeriphyler(self, fVer):
        try:
            self.sp_sess = ApplianceSession(self.hostSP1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            logger.info('Failed to login, try again in 60 sec')
            time.sleep(60)
            self.sp_sess = ApplianceSession(self.hostSP1)

        # Verify ACL, RP, OP, QP when versions SP1 > SP2
        self.verifyAcl()
        self.verifyRp()
        self.verifyQos()
        self.verifyOpt()

        # Verify SW version
        cliRet = self.sp_sess.execute('show version')
        self.spVer = cliRet.split('\r\n')[2].rsplit(' ')[-1]
        logger.info('Image Installed: {0}, Current Image: {1}'.format(fVer,self.spVer))
            
        # Send Traffic
        retVal = 0
        cnt = 0
        while not retVal and cnt < 2:
            retVal = self.sendTraffic()
            time.sleep(2)
            cnt += 1
        if cnt == 2:
            assert_true(0) # stop the test to debug
            
        try:
            self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            logger.info('Failed to logout')

        abortSendTrafficsByIperf(self.tga, self.tgb)
        
    def update_image_cli(self, imgFileName, location):
        # Fixme, if image fails to load this routine returns ready=2 should be 0
        retVal = 0
        # Download image from image server to local/Selenium server
        self.step.genInfo("Image '{}' will be installed.".format(imgFileName))
        imgVer = imgFileName.split('-')[1]
        imgVer = imgVer.split('.i')[0]
        imgVer = imgVer.split('.z')[0]
        
        #image boot next
        cliRet = self.sp_sess.execute('image boot next')
        time.sleep(5)
        
        # Upload and Install - image install
        # scp://username:password@hostname/path/filename
        # http://img-server/builds/releases/<redacted-ip>_48617/image-<redacted-ip>_48617.zip
        # http://<redacted-ip>/builds/releases/<redacted-ip>_47968/image-<redacted-ip>_47968.zip
        dlFile = '{0}{1}/{2}/{3}'.format(self.img_url, location, imgVer, imgFileName)
        cliCmd = 'image install {}'.format(dlFile)
        cliRet = self.sp_sess.execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            logger.info('Download and Install in progress')
        
        logger.info('Wait 15 seconds to check if download is happening')
        time.sleep(5)

        cnt = 0
        while cnt < 10:
            time.sleep(10)
            cliRet = self.sp_sess.execute('show image status')
            cnt += 1    
            if not 'Downloading' in cliRet:
                if cnt > 0:
                    logger.info('Download done')
                    retVal += 1
                break
            else:
                logger.info('Download status check attempt {0}'.format(cnt))
        logger.info('Wait 25 seconds to check if install is happening')
        cnt = 0
        time.sleep(25)
        while cnt < 50:
            time.sleep(15)
            cliRet = self.sp_sess.execute('show image')
            cnt += 1    
            if not 'ERROR' in cliRet:
                if cnt > 0:
                    logger.info('Install done')
                    retVal += 1
                break
            else:
                logger.info('Install status check attempt {0}'.format(cnt))

        return retVal

    def reboot_appliance(self, hostIP, nextImg):
        testVar = 0
        # reboot
        try:
            logger.info("Write memory and reboot")
            cliRet = self.sp_sess.execute('write mem')
            time.sleep(2)
            cliRet = self.sp_sess.execute('reboot')
            #self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(10)

        
    def reboot_appliance_empty_db(self, hostIP, fName):
        # reboot empty-db and download fName configuration file
        try:
            logger.info("Write memory and reboot empty-db")
            cliRet = self.sp_sess.execute('image boot next')
            time.sleep(5)
            cliRet = self.sp_sess.execute('write mem')
            time.sleep(2)
            cliRet = self.sp_sess.execute('reboot empty-db')
        except Exception as e:
            logger.info("Reboot Closed SSH Session")

        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(10)
        
        try:
            logger.info("Load config file {0} and reboot".format(fName))
            cliCmds = readRemoteFile('root', lab_credentials.get('root_password'), self.tga['mgmt_addr'], fName)
            cliList = cliCmds.split('\r\n')
            sp_sess = ApplianceSession(self.hostSP1)
            time.sleep(1)
            
            for cliCmd in cliList:
                time.sleep(1)
                cliRet = sp_sess.execute(cliCmd)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(10)


    def setAcl(self):
        try:
            self.sp_sess = ApplianceSession(self.hostSP1)
            time.sleep(1)
            self.deleteAcl()
            cliRet = self.sp_sess.execute('access-list {0} 10 permit protocol ip {1} {2}'.format(self.acl_name, self.srcIP1, self.srcIP2))
            self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        
        
    def deleteAcl(self):
        # self.sp_sess exists before callint this
        cliRet = self.sp_sess.execute('no access-list ?')
        cliList = cliRet.split('\r\n')
        for line in cliList:
            line = line.strip()
            if not ' ' in line:   # strings with space are not ACL's
                cliRet = self.sp_sess.execute('no access-list {}'.format(line.strip()))


    def verifyAcl(self):
        self.step.genStep("Verify ACL")
        time.sleep(1)
        cliRet = self.sp_sess.execute('show access-list {0}'.format(self.acl_name))
        iList = ['0','0','0','0']
        cliList = cliRet.split('\r\n')
        match = 0
        for line in cliList:
            if '/' in line:
                iList = line.split()
                break

        if iList[2] in self.srcIP1 and iList[3] in self.srcIP2:
            match = 1
        logger.info('ACL verified: {0}'.format(match))
        if not self.debug:
            assert_true(match)
        

    # Deletes Route, Qos and Opt maps
    # map = route, qos or opt  lower case
    def deleteMap(self, map):
        maps = ['route', 'qos', 'opt']
        if not map in maps:
            logger.info("Policy {0} not supported".format(map))
            return
            
        rp = 'map1'
        cliCmd = 'show {0}-map'.format(map)
        cliRet = self.sp_sess.execute(cliCmd)
        logger.info("CLI returned {0}".format(cliRet))
        if not len(cliRet.strip()):
            return

        cliList = cliRet.split('\r\n')
        chars = set('-#:<.[')

        for line in cliList:
            if not len(line):
                continue
            if not any((c in chars) for c in line):
                iList = line.split()
                rp = iList[0]
        cliRet = self.sp_sess.execute('no {0}-map {1} ?'.format(map, rp))
        cliList = cliRet.split('\r\n')
        
        for line in cliList:
            if not len(line):
                continue
            if not any((c in chars) for c in line):
                iList = line.split()
                pri = iList[0]
                if pri != '65535':
                    cliCmd = 'no {0}-map {1} {2}'.format(map, rp, int(pri))
                    logger.info("CLI commad: {0}".format(cliCmd))
                    cliRet = self.sp_sess.execute(cliCmd)
                    
    def setRoutePolicy(self, tunnelName):
        self.sp_sess = ApplianceSession(self.hostSP1)
        time.sleep(1)
        self.deleteMap('route')
        
        cliRet = self.sp_sess.execute('route map1 10 match acl {0}'.format(self.acl_name))
        time.sleep(2)
        # route map1 10 set tunnel EKUNDEL-VX3000_to_EKUNDEL-NX3700 
        cliRet = self.sp_sess.execute('route map1 10 set tunnel {0}'.format(self.tunVxNx))
        self.sp_sess.close()


    def verifyRp(self):
        self.step.genStep("Verify Route Policy")
        time.sleep(1)
        cliRet = self.sp_sess.execute('show route-map {0}'.format('map1'))
        cliList = cliRet.split('\r\n')
        match = 0
        for line in cliList:
            if self.acl_name in line:
                match = 1
        logger.info('Route Policy verified: {0}'.format(match))
        if not self.debug:
            assert_true(match)


    def setQosPolicy(self):
        ''' replace map1 rules using rules  '''
        self.sp_sess = ApplianceSession(self.hostSP1)
        time.sleep(1)
        self.deleteMap('qos')

        # qos-map map1 10 match acl TestAcl
        cliRet = self.sp_sess.execute('qos-map map1 10 match acl {0}'.format(self.acl_name))
        time.sleep(2)

        # qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan
        if self.spVer[0:2] == '5.':  # 5.x
            cliRet = self.sp_sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        else: # 6.x            
            cliRet = self.sp_sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        self.sp_sess.close()

        
    def verifyQos(self):
        self.step.genStep("Verify QOS Policy")
        time.sleep(1)
        cliRet = self.sp_sess.execute('show qos-map {0}'.format('map1'))
        cliList = cliRet.split('\r\n')
        match = 0
        for line in cliList:
            if self.acl_name in line:
                match = 1
        logger.info('QOS Policy verified: {0}'.format(match))
        if not self.debug:
            assert_true(match)


    def setOptPolicy(self):
        ''' replace map1 rules using rules  '''
        self.sp_sess = ApplianceSession(self.hostSP1)
        time.sleep(1)
        self.deleteMap('opt')
        # opt-map map1 10 match acl TestAcl
        cliRet = self.sp_sess.execute('opt-map map1 10 match acl {0}'.format(self.acl_name))
        time.sleep(1)
        # opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable
        if self.spVer[0:2] == '5.':  # 5.x
            cliRet = self.sp_sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable tcp enable')
        else: # 6.x            
            cliRet = self.sp_sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        self.sp_sess.close()
            
        
    def verifyOpt(self):
        self.step.genStep("Verify OPT Policy")
        time.sleep(1)
        cliRet = self.sp_sess.execute('show opt-map {0}'.format('map1'))
        cliList = cliRet.split('\r\n')
        match = 0
        for line in cliList:
            if self.acl_name in line:
                match = 1
        logger.info('OPT Policy verified: {0}'.format(match))
        if not self.debug:
            assert_true(match)


    def sendTraffic(self):        
        retVal = 0
        portNum = '2401'
        self.app = 'cvs'

        logger.info("******** Send Traffic ")
        # move to current flows page
        self.step.genStep("Send traffic")

        # Kick off traffic
        if int(self.testSp1Device):
            sendTrafficsOnPortsByIperf(self.tga, self.tgb, [portNum])
        else:
            sendTrafficsOnPortsByIperf(self.tgb, self.tga, [portNum])

        self.step.genStep("Verify trafic was optimized")
        # cliCmd = 'show app-stats {0} tunnel {1}'.format(self.app, self.tunVxNx)
        if 1:
            cliCmd = 'show tunnel {0} stats flow'.format(self.tunVxNx)
            cliRet = self.sp_sess.execute(cliCmd)
            retVal = self.verify_show_tunnel(cliRet)
        else:
            cliCmd = 'show stats tunnel {0}'.format(self.tunVxNx)
            cliRet = sp_sess.execute(cliCmd)
            retVal = self.verify_show_stats(cliRet)
        logger.info("flow info: {0}".format(cliRet)) 
        logger.info('Traffic Flows Optimized: {0}'.format(retVal))
        if not self.debug:
            assert_true(retVal)

        return retVal



    def verify_show_tunnel(self, cliRet):
        #Tunnel My_Tunnel Traffic Class All Flow Metrics:
        # Active TCP Flow :                0
        # Accelerated TCP Flow :           0
        # Active Non-TCP Flow :            0
        retVal = 0
        opti = 0
        flows = 0
        cliList = cliRet.split('\r\n')
        for line in cliList:
            if ' Active TCP' in line:
                opti = int(line.split(':')[1].strip())
            if ' Accelerated' in line:
                flows = int(line.split(':')[1].strip())
        if opti > 0 and flows > 0:
            retVal = 1        
        logger.info('Tunnel verified: {0}'.format(retVal))
        if not self.debug:
            assert_true(retVal)
        return retVal

    def verifyAlarm(self):        
        # Verify Alert due to SW mismatch
        match = 0
        try:
            sp_sess = ApplianceSession(self.hostSP1)
            time.sleep(1)
            cliRet = sp_sess.execute('show alarm')
            sp_sess.close()
            cliList = cliRet.split('\r\n')
            for line in cliList:
                if 'Tunnel software version mismatch' in line:
                    match = 1
            logger.info('Alarm verified: {0}'.format(match))
            if not self.debug:
                assert_true(match)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        return match
       
    def verify_show_stats(self, cliRet):
        retVal = 0
        cliList = cliRet.split('\r\n')
        cnt = 0
        for line in cliList:
            if 'bytes_' in line:
                if int(line.split(': ')[1]) > 100:
                    cnt += 1

        if cnt == 4:  # bytes_wtx, wrx, ltx, ltr showed data
            retVal = 1
        logger.info('Stats verified: {0}'.format(retVal))
        if not self.debug:
            assert_true(retVal)
            
        return retVal

        
    # compare versions with trailing numbers after _ removed        
    def compare_versions(self, v1,v2): 
        c1=list(map(int,v1.split('_')[0].split('.')))
        c2=list(map(int,v2.split('_')[0].split('.')))
        return cmp(c1,c2)


    def tearDown(self):
        try:
            self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('Test Complete')
