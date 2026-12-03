import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import requests


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_833_configuration_failure_error
]
class test_CFD_TE_833_configuration_failure_error(TestCase):
    """
    VXOA-: configuration failure error [Update failed for POST: 1
    Invalid node: no associated module for /net/if2/config/virtual/loopback/lo0/vrf_id]
    Features: CFD TE-833
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.app_sess = ApplianceSession(self.sp1)

        # self.beyond910 = compareApplianceVersion(self.app_sess, "9.1.0")

        self.step.genStep("Delete Loop back")
        post_data = {}
        appliancePostBySp(RestURL.LOOPBACK, post_data, self.sp1)

        self.step.genStep("Create Loop back")
        post_data={
                         "lo0": {
                                "admin": True,
                                 "ipaddr": (lab_credentials.get('ip_3025')),
                                 "nmask": 24,
                                 "label": "",
                                 "zone": 0
                                 }
                     }

        appliancePostBySp(RestURL.LOOPBACK, post_data, self.sp1)

        self.step.genStep("Verify Loop back")
        loopback = applianceGetBySp(RestURL.LOOPBACK, self.sp1)
        act_ip = loopback['lo0']['ipaddr']
        assert_equal(act_ip,(lab_credentials.get('ip_3025')))

    def test_CFD_TE_833_configuration_failure_error(self):

        self.init()

        config = {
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
                "isUserDefinedIPSecUDPPort": False
              }
            },
            "coordinates": {
              "latitude": None,
              "longitude": None
            },
            "overlayRegion": 0,
            "password": {
              "password": lab_credentials.get('web_password')
            },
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
            "loopback": {
              "lo0": {
                "admin": True,
                "ipaddr": (lab_credentials.get('ip_3025')),
                "nmask": 24,
                "label": "",
                "zone": 0,
                "vrf_id": 0
              }
            }
            }
            }
        self.step.genStep("Apply Applinace ecva Configuration wizard")
        responce = self.validateApplianceWizard(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % '3.NE', config)

        self.step.genStep("Validate Responce code on applying Configuration Wizard")
        assert_equal(responce.status_code, 200)
        assert_equal(responce.reason, 'OK')
        assert_true(responce.content)


    def validateApplianceWizard(self,tail_url, post_data):
        cookie = createGmsRestSession()
        host = GmsTestGlobals.getGMSHost()
        url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
        data = json.dumps(post_data)
        t = cookie.split(";")
        logger.info("Post data to GMS Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*)', t[0])[0]
        responce = requests.post(url, data=data,  headers={'X-XSRF-Token': x_xsrf_token,'Content-Type': 'application/json', 'Cookie': cookie},
                                 verify=False)
        return responce

    def tearDown(self):
        try:
            self.app_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)