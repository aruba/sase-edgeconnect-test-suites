import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import base64
import os
from api.common.utils import doScp

pytestmark = [
    pytest.mark.systemtest_vxoa_offshore7,
    pytest.mark.system_https_certificate,
    pytest.mark.TestCertificateExpireIn5Minutes
]
class TestCertificateExpireIn5Minutes(FlowsHelpers, TestCase):
    """
    VXOA-28444: Verify Certificate Expiry is Handled Correctly
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.certs_path = "resources/certs/"
        self.https_key_file = self.certs_path + 'domain_https.key'
        self.https_crt_file = self.certs_path + 'domain_https.crt'
        self.https_csr_file = self.certs_path + 'domain_https.csr'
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
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.init()

    def __installHttpsCertificates(self):
        # Install Https Certificates on both appliances
        # Ssl certificates are well-prepared under local directory "resources/certs/"
        self.step.genStep('Add HTTPS Certificates: %s, %s on both appliances.' % (self.https_crt_file, self.https_key_file))
        json_data = {}
        json_data['certificateData'] = self.__64encodeFile(self.https_crt_file)
        json_data['chain'] = ""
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

    def test_CertificateExpireIn5Minutes(self):
        self.step.genStep('Generate https certificate expired in five minutes')
        doScp(self.tgs[0]['login'], self.tgs[0]['password'], self.tgs[0]['mgmt_addr'], '/tmp/', [self.https_key_file, self.https_csr_file, self.https_crt_file])

        self.step.genInfo("Generate previous date and time.")
        time_before = self.tgs[0]["tgsess"].execute("date --date='-24 hour +3 minute'")

        self.step.genInfo("Set to previous date and time.")
        self.tgs[0]["tgsess"].execute('date -s "%s"' % time_before)

        self.step.genInfo("Generate a certificate expired in 3 minutes")
        self.tgs[0]["tgsess"].execute('openssl x509  -signkey /tmp/domain_https.key -in /tmp/domain_https.csr -req -days 1 -out /tmp/domain_expire.crt')

        self.step.genInfo('Copy file to local host')
        content = self.tgs[0]["tgsess"].execute('cat /tmp/domain_expire.crt')
        os.system('echo "%s" > /tmp/domain_expire.crt' % content)
        self.https_crt_file = "/tmp/domain_expire.crt"

        self.step.genInfo("Set date and time to back.")
        time_now = self.tgs[0]["tgsess"].execute("date --date='+24 hour -3 minute'")
        self.tgs[0]["tgsess"].execute('date -s "%s"' % time_now)

        self.step.genStep('Install https certificate.')
        self.__installHttpsCertificates()

        self.step.genStep('Wait for 6 minutes')
        time.sleep(360)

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
                    if key == "valid_to":
                        applianceCliToShell(self.spsessions[0])
                        output = self.spsessions[0].execute("date") #Mon Jun 19 09:33:21 UTC 2017
                        #valid_to: Jun 12 09:30:40 2018 GMT
                        assert_true( datetime.datetime.strptime(value, "%b %d %H:%M:%S %Y %Z") <  datetime.datetime.strptime(output, "%a %b %d %H:%M:%S %Z %Y"))

    def tearDown(self):
        try:
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
