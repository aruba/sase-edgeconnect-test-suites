import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import base64
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_offshore7,
    pytest.mark.system_https_certificate,
    pytest.mark.TestDowngradeAfterInstalledHttpsCertificate
]
class TestDowngradeAfterInstalledHttpsCertificate(FlowsHelpers, TestCase):
    """
    VXOA-28402: Downgrade SP after installation of Custom Certificate
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.certs_path = "resources/certs/"
        self.https_key_file = self.certs_path + 'domain_https.key'
        self.https_crt_file = self.certs_path + 'domain_https.crt'
        self.https_pem_file = self.certs_path + 'root.pem'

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

        self.orig_version = ApMgmGlobals.getApVer()
        self.sp_name = ["spa", "spb"]
        self.init()

    def __getPreviousVersion(self):
        version_array = self.orig_version.split(".")
        if int(version_array[2]) >= 1:
            version_array[2] = str(int(version_array[2]) - 1)
            return ".".join(version_array[:3])
        else:
            version_array[1] = str(int(version_array[1]) - 1)
            return ".".join(version_array[:2])

    def __installHttpsCertificates(self):
        # Install Https Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add HTTPS Certificates: %s, %s on both appliances.' % (self.https_crt_file, self.https_key_file))
        json_data = {}
        json_data['certificateData'] = self.__64encodeFile(self.https_crt_file)
        json_data['chain'] = self.__64encodeFile(self.https_pem_file)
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

    def __getFileContent(self, fileName):
        with open(fileName, "r") as file:
            file_string = file.read()
            return file_string

    def __64encodeFile(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read())
            self.step.genInfo(encoded_string)
            return encoded_string

    def test_DowngradeAfterInstalledHttpsCertificate(self):
        self.step.genStep('Install https certificate.')
        self.__installHttpsCertificates()

        self.step.genStep('Downgrade to a previous version on appliance.')
        previous_version = self.__getPreviousVersion()
        self.image = appliancehelper.getLatestImageVersion(previous_version)

        location = "http://mi3/builds/latest/image-%s.img" % self.image
        self.__update_image_cli(location)

        self.__reboot_appliance()

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        time.sleep(20)
        self.step.genStep('Verify no issue exists.')
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Ensure there is no alarms and system is in normal on %s" % self.sp_name[num])
            self.__verifyAlarm(sess, 1)

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x or 'license' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def __verifyAlarm(self, spsession, alarm_cnt):
        """
        offshore4-VXB (config) # show alarms outstanding
        #   Seq  Date                Type  Sev A Source             Description
        --- ---- ------------------- ----- --- - ------------------ -----------------
          1    1 2016/08/30 18:38:48    SW WAR N system             Admin password is not yet changed
        offshore4-VXB (config) # show alarms summary
        Alarm Summary counts:
         Outstanding Alarms: 1

         Critical Alarms:    0
         Major Alarms:       0
         Minor Alarms:       0
         Warning Alarms:     1

         Tunnel Alarms:      0  Traffic Class Alarms: 0
         Equipment Alarms:   0  Software Alarms: 1
        """
        spsession.execute("show alarms outstanding")
        response = spsession.execute("show alarms summary")
        alarm_act = re.findall(r'Outstanding Alarms:\s*(\d+)', response, re.M)[0]
        self.step.genInfo("Outstanding Alarms: %s, Expected: %s" % (alarm_act, alarm_cnt))
        assert_true(int(alarm_act) <= 1 or int(alarm_act) <= int(alarm_cnt))

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        self.spsessions[0].execute('boot system next')
        self.spsessions[1].execute('boot system next')
        time.sleep(5)

        cliCmd = 'image install {}'.format(location)
        cliRet = self.spsessions[0].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        cliRet = self.spsessions[1].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[0].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __reboot_appliance(self):
        # reboot
        # self.spsessions[0].execute('reboot empty-db next')
        self.spsessions[1].execute('boot system next')
        self.spsessions[0].execute('boot system next')

        for num, sess in enumerate(self.spsessions):
            self.__restoreInterfaces(sp=num)

        self.spsessions[0].execute('wr m')
        self.spsessions[1].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.spsessions[1].execute('reboot')
        #self.spsessions[1].execute('reboot empty-db next')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(20)

    def tearDown(self):
        try:
            self.step.genStep('Restore all appliances to the original version.')
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
