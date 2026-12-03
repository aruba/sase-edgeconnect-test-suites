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
    pytest.mark.TestNotLooseCustomCertificateAfterRebootSp
]
class TestNotLooseCustomCertificateAfterRebootSp(FlowsHelpers, TestCase):
    """
    VXOA-28403: Should not loose the Custom Certificat Setting after Reboot of SP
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

    def test_NotLooseCustomCertificateAfterRebootSp(self):
        self.step.genStep('Install https certificate.')
        self.__installHttpsCertificates()

        self.step.genStep('Downgrade to a previous version on appliance.')

        self.__reboot_appliance()

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.__verifyHttpsCertificates()

    def __verifyHttpsCertificates(self):
        # Install SSL Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('verify HTTPS Certificates: %s, %s on both appliances.' % (self.https_crt_file, self.https_key_file))

        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Get the ssl certs by appliance %s API.' % appName)
            resRes = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG, app)
            self.step.genInfo(self.__getFileContent(self.https_crt_file))
            for item in resRes['results']:
                for key, value in item.items():
                    if key == "cert":
                        assert_equal(value, self.__getFileContent(self.https_crt_file))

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
