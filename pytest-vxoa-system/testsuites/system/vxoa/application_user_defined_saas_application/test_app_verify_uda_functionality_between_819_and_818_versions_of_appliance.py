import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verify_uda_functionality_between_819_and_818_versions_of_appliance,
    pytest.mark.skip()
]
class TestAppVerifyUdaFunctionalityBetween819and818VersionsOfAppliance(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verify User defined SaaS apps functionality between 8.1.9 and 8.1.8 versons of appliance
    1.Load VXA with 8.1.8 version and VXB with 8.1.9 version.
    2.Enable the user defined Saas app for Optimization and advertise on both the appliances
    3.From TGA initiate https traffic to the user defined SaaS Site
    author: wwei

    https://<redacted-ip>/<redacted-ip>_71827/rest/json/install
    """

    def test_AppVerifyUdaFunctionalityBetween819and818VersionsOfAppliance(self):

        self.version = getApplianceVersion(self.spsessions[0], ret='full')

        self.step.genStep("Load vxa with 8.1.8 version and vxb with 8.1.9 version.")
        self.image_url = "http://img-server/builds/latest/image-%s.img"

        data={"downloadOption": "url", "installOption": "install_reboot",
         "options": {"image_url": ("http://hq-img-srv/builds/latest/image-" + lab_credentials.get('ip_0353') + "_71532.img")}}
        appliancePost("install",data)
        time.sleep(300)
        self.setUp()
        address_list = [{"subnet": self.subnet_9, "reachableIp": self.reachableIp_9, "pingMethod": "TCP", "pingPort": 443}]

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationCustom("Ecorg", "Ecorg", "*.<redacted-domain>", address_list,self.saasid)

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas = getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str = userdefine_saas['25001']['application']
        assert_true(str, 'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(300)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data = applianceGet("cloudApplications/config")
        str2 = spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True, True, 500, otherapp='yes')

        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains = self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data = ' '.join(data_activeDomains.split())
        b = re.findall(r'\*.<redacted-domain>', test_data)
        assert_true('*.<redacted-domain>' in b)

        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data = self.tga.execute("openssl s_client -connect <redacted-domain>:443 &")
        time.sleep(5)
        flows_data = applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg in flows")
        target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data, "Ecorg", self.reachableIp_9)

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data, "No", "No")
        time.sleep(1)

    def tearDown(self):
        try:
            self.step.genStep("delete userdefined saas application on gms")
            self.deleteGmsUserdefinedSaasApplication()
            self.synchronizeApplianceConfiguration()
            time.sleep(300)
            data = {"downloadOption": "url", "installOption": "install_reboot","options": {"image_url": "http://hq-img-srv/builds/latest/image-%s.img"%(self.version)}}
            appliancePost("install", data)
            time.sleep(300)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
















