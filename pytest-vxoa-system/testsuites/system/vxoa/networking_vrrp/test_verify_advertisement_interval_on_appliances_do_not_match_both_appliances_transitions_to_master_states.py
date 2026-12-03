import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp
]
class test_verify_advertisement_interval_on_appliances_do_not_match_both_appliances_transitions_to_master_states(
    SystemVxoaVRRPTemp_2, TestCase):
    """
    vrrp 25
    Verify that if the Advertisement interval on the appliances do not match, both the appliances transitions to Master states
    author: wwei
    """

    def test_verify_advertisement_interval_on_appliances_do_not_match_both_appliances_transitions_to_master_states(
            self):

        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1], advtimer=5)
        self.config_vrrp('130', self.vrrp_ip, self.sps[2], advtimer=10)
        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'], "master")

        tcpdump_ecvb = self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        self.step.genStep("a.IP header TTL value should be 255")
        assert_true("ttl 255" in tcpdump_ecvb)

        self.step.genStep("b.Protocol field in IP header should be 112 (VRRP)")
        assert_true("VRRP (112)" in tcpdump_ecvb)

        self.step.genStep("c.IP Source should be LAN0 address of ECVA")
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)

        self.connectAppliance()
        time.sleep(1)

    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[2])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)