import lab_credentials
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
    pytest.mark.TestUpgradeAfterInstalledHttpsCertificate
]
class TestUpgradeAfterInstalledHttpsCertificate(FlowsHelpers, TestCase):
    """
    VXOA-28401: Upgrade SP after installation of Custom Certificate
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.certs_path = "resources/certs/"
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

        self.orig_version = ApMgmGlobals.getApVer()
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

    def __verifyHttpsCertificates(self):
        # Install SSL Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('verify HTTPS Certificates: %s, %s on both appliances.' % (self.https_crt_file, self.https_key_file))

        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Get the ssl certs by appliance %s API.' % appName)
            resRes = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG, app)
            self.step.genInfo(self.__getFileContent(self.https_crt_file))
            self.step.genInfo(self.__getFileContent(self.https_key_file))
            for item in resRes['results']:
                for key, value in item.items():
                    if key == "cert":
                        assert_equal(value, self.__getFileContent(self.https_crt_file))

    def __getFileContent(self, fileName):
        with open(fileName, "r") as file:
            file_string = file.read()
            return file_string

    def __64encodeFile(self, fileName):
        with open(fileName, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read())
            self.step.genInfo(encoded_string)
            return encoded_string

    def test_UpgradeAfterInstalledHttpsCertificate(self):
        self.step.genStep('Install a previous version on appliance.')
        previous_version = self.__getPreviousVersion()
        UpgradeAppliance.main(['', '-t', self.tb, '-b', previous_version])

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep('Install https certificate.')
        self.__installHttpsCertificates()
        self.orig_version = (lab_credentials.get('ip_0312') + "_65790")
        self.step.genStep('Upgrade to the latest version on appliance.')
        self.image = appliancehelper.getLatestImageVersion(self.orig_version)
        location = "http://mi3/builds/latest/image-%s.img" % self.image
        self.__update_image_cli(location)

        self.__reboot_appliance()

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep('Verify https certificate exists.')
        self.__verifyHttpsCertificates()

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
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(20)

    def tearDown(self):
        try:
            #self.step.genStep('Restore all appliances to the original version.')
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
