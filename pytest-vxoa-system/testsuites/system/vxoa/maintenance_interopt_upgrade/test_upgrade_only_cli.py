import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
from distutils.version import StrictVersion
import lab_credentials
#from testsuites.system.common.RestTools import RestTools
import pdb

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.systemtestsNo,
    pytest.mark.test_swupgrade_cli_to_final
]
class TestSWUpgradeNoWriteMemValidation(TestCase):
    """
    Verify the appliance can be upgraded without saving the configuration prior to reboot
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
        self.step.genStep("Image Update Testing")
        time.sleep(0.5)
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]  # SP1=VX side
        self.tgb = tgs_info[1]  # SP2=NX side
        sp1_name = self.hostSP1["name"].upper() # VX
        sp2_name = self.hostSP2["name"].upper() # NX
        self.debug = 1

        if int(self.testSp1Device):
            self.tunVxNx = "%s_to_%s" % (sp1_name, sp2_name)
            self.hostIP = self.hostSP1
            self.srcIP1 = "{0}/{1}".format(self.tga['app_ip'].rsplit('.',1)[0] + '.0', '24')
            self.srcIP2 = "{0}/{1}".format(self.tgb['app_ip'].rsplit('.',1)[0] + '.0', '24')
        else:
            self.tunVxNx = "%s_to_%s" % (sp2_name, sp1_name)
            self.hostIP = self.hostSP2
            self.srcIP2 = "{0}/{1}".format(self.tga['app_ip'].rsplit('.',1)[0] + '.0', '24')
            self.srcIP1 = "{0}/{1}".format(self.tgb['app_ip'].rsplit('.',1)[0] + '.0', '24')


    def test_SWUpgradeInteroperability(self):
        self.step.genStep("Start Upgrade and Image Testing")
        #pdb.set_trace()
        for imgFileName in self.imageVersions:
            ######### Step 1 ###############
            # Select local file, Upload Image and verify image was uploaded
            imgVer = imgFileName.split('-')[1]
            imgVer = imgVer.split('.i')[0]
            imgVer = imgVer.split('.z')[0]
                        
            self.step.genStep("Upload image: {}".format(imgFileName))
            self.sp_sess = ApplianceSession(self.hostIP)

            ready = 0
            #image install http://<redacted-ip>/builds/releases/<redacted-ip>_55428/image-<redacted-ip>_55428.zip
            ready = self.update_image_cli(imgFileName, self.img_location)
            
            # reboot
            if ready == 2: # Empty DB to go to a lower version SW
                self.reboot_appliance_empty_db(self.hostIP)

            # Verify image version
            self.theVersionTest(imgVer) 

            ######### Step 2 ###############
            # Go to final version
            self.step.genStep("Upload image: {}".format(self.finalVersion))
            fVer = self.finalVersion.split('-')[1]
            fVer = fVer.split('.i')[0]
            fVer = fVer.split('.z')[0]

            self.sp_sess = ApplianceSession(self.hostIP)
            # get show clock, then when the upgrade fails, verify the log message has a time stamp after this time
            # Get appliance time
            self.showClock = self.sp_sess.execute('show clock')           

            ready = 0
            ready = self.update_image_cli(self.finalVersion, self.fin_img_location)
            if ready == 2:
                self.reboot_appliance(self.hostIP)

            # Verify image version
            self.theVersionTest(fVer) 
            if 0:
                try:
                    fName = self.configFile7x
                    logger.info("Load config file {0} and reboot".format(fName))
                    cliCmds = readRemoteFile('root', lab_credentials.get('root_password'), self.tga['mgmt_addr'], fName)
                    cliList = cliCmds.split('\r\n')
                    sp_sess = ApplianceSession(self.hostIP)
                    time.sleep(1)
                    
                    for cliCmd in cliList:
                        time.sleep(1)
                        cliRet = sp_sess.execute(cliCmd)
        
                    #sp_sess.close()
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                pingCtl = appliance_online_test(self.hostIP)
    
                # Verify image version
                self.theVeriphyler(fVer) 
            
        
    def theVersionTest(self, swVer):
        retVal = 0
        try:
            self.sp_sess = ApplianceSession(self.hostIP)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            logger.info('Failed to login, try again in 60 sec')
            time.sleep(60)
            self.sp_sess = ApplianceSession(self.hostIP)

        # Verify SW version
        cliRet = self.sp_sess.execute('show version')
        self.spVer = cliRet.split('\r\n')[2].rsplit(' ')[-1]
        logger.info('Image Installed: {0}, Current Image: {1}'.format(swVer,self.spVer))

        time.sleep(1)
        
        if self.compare_versions(swVer, self.spVer) == 0:
            retVal = 1    
        else:
            logger.info('Image Upgrade Test Failed')

        cliRet = self.sp_sess.execute('show log matching "Unable to validate upgraded database"')           
        cliList = cliRet.split('\r\n')

        # find the last entry for database error 
        logLine = ""
        for line in cliList:
            if "Invalid buffer size" in line:
                logLine = line

        if logLine:
            logger.info("Log message {0}".format(logLine))
            logDate = logLine.split('ecorg')[0]
            logM = logDate.split()[0]
            logM = self.monthToNum(logM)
            logD  = logDate.split()[1]
            logT = logDate.split()[2]
            logY = logDate.split()[3]
            logDD = '{0} {1} {2} {3}'.format(logM, logD, logT, logY)

            # Get appliance time
            #self.showClock = self.sp_sess.execute('show clock')           
            cliList = self.showClock.split('\r\n') 
            for line in cliList:
                if "Time:" in line:
                    logTime = line.split()[1]
                if "Date:" in line:
                    logYear = line.split()[1].split("/")[0]
                    logMonth = int(line.split()[1].split("/")[1])
                    logDay = line.split()[1].split("/")[2]
                    
            dateStr = '{0} {1} {2} {3}'.format(logMonth, logDay, logTime, logYear)
            #pdb.set_trace()
            
            if logMonth == logM and logYear == logY and logDay == logD:
                # check logtimes are close
                logTl1 = logT.split(':')
                logTl2 = logTime.split(':')

            #compare time : May 20 22:38:14 2015
            #localTime = datetime.datetime.now()
            #msg = localTime.strftime("%Y-%m-%d-%H:%M:%S, ")
            #msg = localTime.strftime("%m-%d-%H:%M:%S %Y, ")
    
            logger.info("Date Time Captured {0}, Log Date: {1} ".format(dateStr, logDD))
        self.sp_sess.close()
        
        return retVal

        
    def update_image_cli(self, imgFileName, location):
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
        # Fixme, test should stop if no Download is detected as if image name is wrong 
        cnt = 0
        while cnt < 20:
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
        time.sleep(15)
        while cnt < 20:
            time.sleep(10)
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

    def reboot_appliance(self, hostIP):
        # reboot
        try:
            logger.info("Reboot, but don't save changes")
            cliRet = self.sp_sess.execute('reboot')
            time.sleep(2)
            cliRet = self.sp_sess.execute('no')
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        print("reboots issued - waiting ...")
        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(20)
            
    def reboot_appliance_empty_db(self, hostIP):
        # reboot empty-db and download fName configuration file
        try:
            logger.info("Reboot empty-db")
            cliRet = self.sp_sess.execute('image boot next')
            time.sleep(2)
            cliRet = self.sp_sess.execute('reboot empty-db')
            time.sleep(2)
            cliRet = self.sp_sess.execute('no')
        except Exception as e:
            logger.info("Reboot Closed SSH Session")

        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(20)
        
        
    # compare versions with trailing numbers after _ removed        
    def compare_versions(self, v1,v2): 
        c1=list(map(int,v1.split('_')[0].split('.')))
        c2=list(map(int,v2.split('_')[0].split('.')))
        return cmp(c1,c2)

    def monthToNum(self, date):
        return{
                'Jan' : 1,
            'Feb' : 2,
            'Mar' : 3,
            'Apr' : 4,
            'May' : 5,
            'Jun' : 6,
            'Jul' : 7,
            'Aug' : 8,
            'Sep' : 9, 
            'Oct' : 10,
            'Nov' : 11,
            'Dec' : 12
        }[date]
                

    def tearDown(self):
        try:
            self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('Test Complete')
