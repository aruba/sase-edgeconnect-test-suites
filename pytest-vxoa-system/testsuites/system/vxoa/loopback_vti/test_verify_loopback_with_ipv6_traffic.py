import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_with_ipv6_traffic
]
class TestVerifyLoopbackWithIPV6Traffic(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52912: Loopback-14 Verify loopback IPV6 address ping and response
    author: ytan
    """
    def init(self):
        pass
        # deleteTunnel(self.spsessions)

    def test_verify_loopback_with_ipv6_traffic(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Configure loopback interface for ipv6")
        json_data = {
            "lo1": {
                "admin": True,
                "ipaddr": (lab_credentials.get('ip6_0026')),
                "nmask": 64,
                "label": "",
                "zone": 0
            }
        }
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.LOOPBACK, json_data, self.sps[0])

        time.sleep(10)
        self.step.genStep("Check loopback interface status")
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip6_0026')),
                                     netmask='64')

        self.step.genStep("Configure ipv6 on vr1")
        self.vrs = createSpecificVRInfo(["auto6-vr1"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_IPV6_VR(self.vrs[0]["vr_sess"])

        self.step.genStep("Configure sub interface on wan0 of appliance ecva")
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan0")

        time.sleep(2)
        self.step.genStep(("Use VR1 to Ping loopback interface " + lab_credentials.get('ip6_0026')))
        output = ""
        for i in range(10):
            output = self.vrs[0]["vr_sess"].execute(("ping " + lab_credentials.get('ip6_0026')))
            self.step.genInfo(output)
            if "100 percent" in output:
                break
            else:
                time.sleep(2)
        assert_true("100 percent" in output)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan0"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {
                        "ip": (lab_credentials.get('ip6_0040')),
                          "mask": "64",
                          "vlan": "",
                          "subif": None,
                          "wanNexthop": (lab_credentials.get('ip6_0041')),
                          "wanSide": True,
                          "lanSide": False,
                          "dhcp": False,
                          "harden": 0,
                          "behindNAT": "none",
                          "label": "",
                          "maxBW": {
                            "outbound": "4000"
                          },
                          "zone": 0,
                          "comment": ""
                }
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        return ret

    def config_IPV6_VR(self, vrsession):
        """
        """
        self.step.genStep(" Config Loopback on VR1. ")
        loopback_cli = ["config t", "ipv6 unicast-routing", "interface GigabitEthernet3",
                   ("ipv6 address " + lab_credentials.get('ip6_0041') + "/64"),
                   ("ipv6 route ::/0 " + lab_credentials.get('ip6_0040')), "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x, timeout=100)

    def unConfig_IPV6_VR(self, vrsession):
        """

        """
        self.step.genStep(" Config Loopback on VR1. ")
        loopback_cli = ["config t", "no ipv6 unicast-routing", "interface GigabitEthernet3",
                        ("no ipv6 address " + lab_credentials.get('ip6_0041') + "/64"),
                        ("no ipv6 route ::/0 " + lab_credentials.get('ip6_0040')), "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x, timeout=100)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
            self.unConfig_IPV6_VR(self.vrs[0]["vr_sess"])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




