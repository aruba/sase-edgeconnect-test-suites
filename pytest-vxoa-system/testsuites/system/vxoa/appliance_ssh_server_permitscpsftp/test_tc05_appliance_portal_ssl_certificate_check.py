import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.appliance_ssh_server_permitscpsftp,
    pytest.mark.test_tc05_appliance_portal_ssl_certificate_check
]
class TestTc05AppliancePortalSslCertificateCheck(TestCase):
    """
    VXOA-60197 : test_tc01_appliance_portal_ssl_certificate_check
    Automation of CFD VXOA-56968
    1. Get the Portal ssl certificate check Configs on the appliance and GMS
    2. Configure for enable of ssl certificate check on both appliance and GMS
    3. Disable the Appliance - portal ssl connectivity settings and check the behaviour
    4. This Disabled status shown for short time in the appliance
    6. Check if the Appliance - portal ssl connectivity settings config overridden by Orch settings after 60 sec
    7. Disable the ssl portal check from the GMS and check
    8. Check if the config accepted right by appliance - GMS config overrides the appliance side configs

    author: bharath.g-m
    """

    def init(self):
        pass

    def test_tc05_appliance_portal_ssl_certificate_check(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # VXs
        self.sp_name = ['autovrfhp-ecva']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.original_app_json_data = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        self.original_gms_json_data = getGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS)

        self.gmsrest = GmsRest()
        self.beyond910 = compareApplianceVersion(self.spsessions[0], "9.1.0")
        assert_equal(True,self.beyond910,"Check for the version to be beond 9.1.0")
        logger.info("beyond910 : %s" % self.beyond910)
        self.step.genStep('Configure the portal ssl connectivity settings and check for expected behaviour')
        app_json_data = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        gms_json_data = getGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS)
        gms_json_data["verifyPortalCert"] = True
        app_json_data["verifyPortalCert"] = True
        appliancePostBySp(RestURL.SECURITY_ADVANCED_SETTINGS, app_json_data, self.sps[0])
        postGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS, gms_json_data)
        time.sleep(60)
        output= self.spsessions[0].execute("internal q i s /cn/jsond/config/security/ssl_cert")
        logger.info("Output: %s" % output)
        match = re.findall(r"ssl_cert/verify_portal = ([a-z]+) \(bool\)", output)
        assert_equal("true",match[0],"portal ssl cert is enabled in appliance")

        app_json_data_conf = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        logger.info("json_data: %s" % app_json_data_conf)
        assert_equal(True, app_json_data_conf["verifyPortalCert"], "")
        gms_json_data_conf = getGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS)
        logger.info("json_data: %s" % gms_json_data_conf)
        assert_equal(True, gms_json_data_conf["verifyPortalCert"],"")
        assert_equal(app_json_data_conf["verifyPortalCert"],gms_json_data_conf["verifyPortalCert"])

        self.step.genStep('Disable the Appliance - portal ssl connectivity settings and check the behaviour')
        app_json_data["verifyPortalCert"] = False
        appliancePostBySp(RestURL.SECURITY_ADVANCED_SETTINGS, app_json_data, self.sps[0])
        time.sleep(5)
        output = self.spsessions[0].execute("internal q i s /cn/jsond/config/security/ssl_cert")
        logger.info("Output: %s" % output)
        self.step.genStep('Check if the config accepted right by appliance within 60 sec')
        match = re.findall(r"ssl_cert/verify_portal = ([a-z]+) \(bool\)", output)
        assert_equal("false", match[0], "portal ssl cert is enabled in appliance")
        app_json_data_conf = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        logger.info("json_data: %s" % app_json_data_conf)
        assert_equal(False, app_json_data_conf["verifyPortalCert"], "")


        self.step.genStep('Check if the Appliance - portal ssl connectivity settings config overridden by Orch settings after 60 sec')
        time.sleep(60)
        output = self.spsessions[0].execute("internal q i s /cn/jsond/config/security/ssl_cert")
        logger.info("Output: %s" % output)
        match = re.findall(r"ssl_cert/verify_portal = ([a-z]+) \(bool\)", output)
        assert_equal("true", match[0], "portal ssl cert is enabled in appliance")
        app_json_data_conf = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        logger.info("json_data: %s" % app_json_data_conf)
        assert_equal(True, app_json_data_conf["verifyPortalCert"], "")


        self.step.genStep('Disable the ssl portal check from the GMS and check')
        gms_json_data["verifyPortalCert"] = False
        postGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS, gms_json_data)
        time.sleep(60)
        gms_json_data_conf = getGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS)
        logger.info("json_data: %s" % gms_json_data_conf)
        assert_equal(False, gms_json_data_conf["verifyPortalCert"], "")
        time.sleep(60)
        app_json_data_conf = applianceGetBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.sps[0])
        logger.info("json_data: %s" % app_json_data_conf)
        assert_equal(False, app_json_data_conf["verifyPortalCert"], "")
        output = self.spsessions[0].execute("internal q i s /cn/jsond/config/security/ssl_cert")
        logger.info("Output: %s" % output)
        self.step.genStep('Check if the config accepted right by appliance')
        match = re.findall(r"ssl_cert/verify_portal = ([a-z]+) \(bool\)", output)
        assert_equal("false", match[0], "portal ssl cert is enabled in appliance")
        assert_equal(app_json_data_conf["verifyPortalCert"], gms_json_data_conf["verifyPortalCert"])


    def tearDown(self):
        try:
            appliancePostBySp(RestURL.SECURITY_ADVANCED_SETTINGS, self.original_app_json_data, self.sps[0])
            postGmsRestSession(RestURL.SECURITY_ADVANCED_SETTINGS, self.original_gms_json_data)
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)