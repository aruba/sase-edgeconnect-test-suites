import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_for_ipv6_basic_function
]
class TestVerifyLoopbackForIPv6BasicFunction(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52911: Loopback-13 Verify capability to create a IPV6 loopback   interface
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)

    def test_verify_loopback_for_ipv6_basic_function(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Used WebUI to create loopback6 and assign Ipv6 address")
        json_data={
                      "lo6": {
                        "admin": True,
                        "ipaddr": (lab_credentials.get('ip6_0138')),
                        "nmask": 128,
                        "label": "",
                        "zone": 0
                      }
                    }
        appliancePostBySp(RestURL.LOOPBACK, json_data, self.sps[0])
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo6', ip_address=(lab_credentials.get('ip6_0138')), netmask='128')

        self.step.genStep(("Create loopback66 interface and assign IPv6 address " + lab_credentials.get('ip6_0027') + "/64"))
        json_data = {
                "admin": True,
                "ipaddr": (lab_credentials.get('ip6_0027')),
                "nmask": 64,
                "label": "",
                "zone": 0
        }
        appliancePostBySp(RestURL.LOOPBACK + "/lo66", json_data, self.sps[0])

        self.step.genStep(("Create lo666 interface and assign IPv6 address " + lab_credentials.get('ip6_0042') + "/48"))
        json_data = {
                "admin": True,
                "ipaddr": (lab_credentials.get('ip6_0042')),
                "nmask": 48,
                "label": "",
                "zone": 0
        }
        appliancePostBySp(RestURL.LOOPBACK + "/lo666", json_data, self.sps[0])

        time.sleep(30)
        self.step.genStep("Check loopback interface status")
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo66', ip_address=(lab_credentials.get('ip6_0027')), netmask='64')
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo666', ip_address=(lab_credentials.get('ip6_0042')), netmask='48')

        time.sleep(100)
        self.step.genStep("Reload appliance and check loopback with Ipv6 adress")
        self.reboot()
        time.sleep(200)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo6', ip_address=(lab_credentials.get('ip6_0138')), netmask='128')
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo66', ip_address=(lab_credentials.get('ip6_0027')), netmask='64')
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo666', ip_address=(lab_credentials.get('ip6_0042')), netmask='48')

        self.step.genStep(("Change IP address of loopback666 to " + lab_credentials.get('ip6_0054') + "/64"))
        json_data = {
                "admin": True,
                "ipaddr": (lab_credentials.get('ip6_0054')),
                "nmask": 64,
                "label": "",
                "zone": 0
        }
        appliancePostBySp(RestURL.LOOPBACK + "/lo666", json_data, self.sps[0])
        time.sleep(30)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo666', ip_address=(lab_credentials.get('ip6_0054')), netmask='64')

        self.step.genStep(("delete loopback interface66 with IPv6 address " + lab_credentials.get('ip6_0027') + "/64"))
        self.step.genStep("Check loopback interface status")
        self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo66')

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo6')
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo66')
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo666')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




