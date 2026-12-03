import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.loopback_mini,
    pytest.mark.test_verify_loopback_bgp_enable
]
class TestVerifyLoopbackBGPEnable(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52908: Loopback-10 Verify that loopback interface can be used for BGP peer sessions
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_loopback_bgp_enable(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Configure loopback interface on Cisco VR1 and ECVA")
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.vrs = createSpecificVRInfo(["auto6-vr1"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], loopback_ip=(lab_credentials.get('ip_2498')))

        self.step.genInfo("Configure ip route to vr loopback on appliance")
        #self.spsessions[0].execute("subnet 50..0.254/32 segment Default nexthop <redacted-ip> interface wan0")
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_2498') + "/32 nexthop " + lab_credentials.get('ip_1512') + " interface wan0"))
        self.step.genInfo("Configure ip route to appliance loopback on VR1")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 " + lab_credentials.get('ip_1511'))])

        self.step.genStep("Configure BGP between Cisco VR1 and ECV1")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_0013')), asn=20, remote_asn=20)
        self.configBGPAppliance(self.spsessions[0], router_id=(lab_credentials.get('ip_0013')), neighbor=(lab_credentials.get('ip_2498')), asn=20, remote_asn=20, vti_interface="lo1")

        self.step.genInfo("Add route on sp and verify vr learned")
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_0138') + "/32 segment Default nexthop 0.0.0.0 interface default metric 50"))
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_0138') + "/32 nexthop 0.0.0.0 interface default metric 50"))
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_0138') + "/32 advertize-bgp enable"))

        time.sleep(20)
        self.step.genStep(("Check BGP peer state, local IP " + lab_credentials.get('ip_0013')))
        output = ""
        for i in range(60):
            num = 0
            logging.info("Iteration: %s/60; Interval: 5 seconds" % (i+1))
            output = self.spsessions[0].execute("show bgp neighbors")
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_0013')) in line and (lab_credentials.get('ip_2498')) in line and "Established" in line:
                        num = num + 1
                    if num == 1:
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbor not in Established state")

        output = ""
        for i in range(20):
            output = self.spsessions[0].execute("show subnet bgp")
            if (lab_credentials.get('ip_2498')) in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_2498')) in output)

        self.step.genStep("Check route table on Ciso VR1")
        output = self.vrs[0]['vr_sess'].execute("show ip route bgp")
        assert_true((lab_credentials.get('ip_0138')) in output)

    def tearDown_Case(self):
        try:
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 " + lab_credentials.get('ip_1511'))])
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=20)
            self.unconfigBGPAppliance(self.spsessions[0])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




