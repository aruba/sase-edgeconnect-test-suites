import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
logger = logging.getLogger(__name__)


pytestmark = [
    pytest.mark.systemtest_vxoa_aruba_central,
    pytest.mark.test_aruba_central_teardown
]
class TestArubaCentralTearDown(SystemVxoaDhcpFailoverTemp,TestCase):
    """
    VXOA-41540: TestArubaCentralSubscriptionFields
    author: <redacted>
    Categiry/Group: systemtest_vxoa_aruba_central
    Feature: Aruba Central Integration
    Supported version: <redacted-ip>

    """

    def init(self):
        assert_true(self.beyond9110, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9110, "Feature not supported in this version, exiting")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        host = dict(GmsTestGlobals.getGMSHost())
        # host['login'] = 'root'
        # host['password'] = '<set-root-password>'
        # GMS root session, used to install software
        self.gms_install_sess = session.Gms_Shell(host)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.init()
        self.aruba_central_json = {}
        self.aruba_central_json['customerId'] = self.drive_data['CustomerID'][0]
        self.aruba_central_json['username'] = self.drive_data['Email'][0]
        self.aruba_central_json['password'] = self.drive_data['Password'][0]
        self.aruba_central_json['clientId'] = self.drive_data['ClientID'][0]
        self.aruba_central_json['clientSecret'] = self.drive_data['ClientSecret'][0]
        self.aruba_central_json['domain'] = self.drive_data['URL'][0]
        self.sp_names = ['a', 'b', 'c', 'd']
        self.preconfig = {
        "preconfigId": "",
        "wizardData": {
            "applianceExtraInfo": {
                "location": {
                    "address": "",
                    "address2": "",
                    "city": "",
                    "state": "",
                    "zipCode": "",
                    "country": ""
                },
                "contact": {
                    "name": "",
                    "email": ""
                },
                "overlaySettings": {
                    "ipsecUdpPort": "",
                    "isUserDefinedIPSecUDPPort":""
                }
            },
            "coordinates": {
                "latitude": "",
                "longitude": ""
            },
            "overlayRegion": 0,
            "subnets": {
                "options": {
                    "auto_subnet": {
                        "self": True,
                        "add_local_lan": True,
                        "add_local_wan": True
                    }
                },
                "data": {
                    "prefix": {}
                }
            },
            "overlays": [],
            "templates": [],
            "loopback": {}
        }
    }

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getApplianceID()
        self.drive_data['ecva'][0] = self.ecva_ne
        self.drive_data['ecvb'][0] = self.ecvb_ne
        self.drive_data['ecvc'][0] = self.ecvc_ne
        self.drive_data['ecvd'][0] = self.ecvd_ne

        # self.mac = self.getMacAddress(self.interfaceName)


    def test_aruba_central_teardown(self):
        try:
            self.step.genStep("Restore Settings")
            self.step.genInfo("===========================================================")
            self.step.genInfo("Add location config to all the appliances")
            self.step.genInfo("===========================================================")

            for nepk in [self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne]:
                appliance_location_Info = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % nepk)
                appliance_location_Info['location'] = {}
                appliance_location_Info['location']['address'] = self.drive_data[nepk][0]
                appliance_location_Info['location']['city'] = self.drive_data[nepk][1]
                appliance_location_Info['location']['state'] = self.drive_data[nepk][2]
                appliance_location_Info['location']['zipCode'] = self.drive_data[nepk][3]
                appliance_location_Info['location']['country'] = self.drive_data[nepk][4]
                self.preconfig['wizardData']['applianceExtraInfo'] = appliance_location_Info
                self.preconfig['wizardData']['coordinates']['latitude'] = self.drive_data[nepk][5]
                self.preconfig['wizardData']['coordinates']['longitude'] = self.drive_data[nepk][6]
                postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % nepk, self.preconfig)

            self.step.genInfo("============================")
            self.step.genInfo("Delete Aruba central config ")
            self.step.genInfo("============================")

            deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
            status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_STATUS)
            if status['connectivity'] == 0:
                self.step.genInfo("Verified Aruba Central account connectivity is not available after deletion")
            else:
                logger.error("Aruba Central account is not deleted")
            assert_true(status['connectivity'] == 0)
               

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def getApplianceID(self):
        sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for mgmt_ip in mgmt_ips:
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK = ids
        self.step.genStep(
            "Appliance %s NEPK: %s, appliance %s NEPK: %s, appliance %s NEPK: %s appliance %s NEPK: %s." % (sps[0]['name'], self.ECVA_NEPK,
                                                           sps[1]['name'], self.ECVB_NEPK,sps[2]['name'], self.ECVC_NEPK,sps[3]['name'], self.ECVD_NEPK))
        return [self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK]
